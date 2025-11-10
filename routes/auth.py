"""
Authentication Routes - Login, Registration, Logout, Google OAuth, Password Reset
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash
from models import db, User, AuditTrail, Cart
from datetime import datetime
import secrets
# from google.oauth2 import id_token
# from google.auth.transport import requests as google_requests
from flask import current_app

auth_bp = Blueprint('auth', __name__)


def log_audit(action, user_id=None, target_table=None, target_id=None):
    """Helper function to log audit trail"""
    try:
        audit = AuditTrail(
            user_id=user_id or (current_user.user_id if current_user.is_authenticated else None),
            action=action,
            target_table=target_table,
            target_id=target_id,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')[:255]
        )
        db.session.add(audit)
        db.session.commit()
    except Exception as e:
        print(f"Audit log error: {e}")


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        try:
            username_email = request.form.get('username_email', '').strip()
            password = request.form.get('password', '')
            
            if not username_email or not password:
                flash('Please fill in all fields', 'error')
                return render_template('login.html')
            
            # Find user by username or email
            user = User.query.filter(
                ((User.username == username_email) | (User.email == username_email)) &
                (User.status == 'active')
            ).first()
            
            if not user:
                log_audit(f"Failed login attempt: {username_email} (user not found)")
                flash('Invalid username/email or password', 'error')
                return render_template('login.html')
            
            # Check password
            if not user.password_hash:
                log_audit(f"Failed login attempt: {username_email} (no password set)")
                flash('Account error: No password set. Please contact support or reset your password.', 'error')
                return render_template('login.html')
            
            if user.check_password(password):
                # Login successful
                login_user(user, remember=request.form.get('remember'))
                user.last_login = datetime.utcnow()
                db.session.commit()
                
                # Log successful login
                log_audit(f"User logged in: {user.username}", user.user_id, 'users', user.user_id)
                
                # Redirect based on role
                if user.is_admin():
                    return redirect(url_for('admin.dashboard'))
                
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('main.index'))
            else:
                # Log failed login
                log_audit(f"Failed login attempt: {username_email} (wrong password)")
                flash('Invalid username/email or password', 'error')
                
        except Exception as e:
            print(f"Login error: {e}")
            import traceback
            traceback.print_exc()
            flash('An error occurred during login. Please try again.', 'error')
    
    return render_template('login.html')


@auth_bp.route('/registration', methods=['GET', 'POST'])
def registration():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # Minimal friction: email + password; username optional (auto from email if missing)
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password', '')

        # Validation
        if not email or not password:
            flash('Please provide your email and a password.', 'error')
            return render_template('registration.html')

        if len(password) < 8:
            flash('Password must be at least 8 characters long', 'error')
            return render_template('registration.html')

        # Derive username from email if not provided, ensure uniqueness
        if not username:
            base_username = email.split('@')[0] if '@' in email else email
            candidate = base_username
            counter = 1
            while User.query.filter_by(username=candidate).first():
                candidate = f"{base_username}{counter}"
                counter += 1
            username = candidate

        # Check if username already exists (if user entered one)
        if User.query.filter_by(username=username).first():
            # If collision with derived username, make it unique
            base_username = username
            counter = 1
            while User.query.filter_by(username=f"{base_username}{counter}").first():
                counter += 1
            username = f"{base_username}{counter}"

        # Check if email exists
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('registration.html')
        
        try:
            # Create new user
            user = User(
                username=username,
                email=email,
                role='customer',
                status='active'
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.flush()  # Get user_id before commit
            
            # Create cart for user
            cart = Cart(user_id=user.user_id)
            db.session.add(cart)
            
            db.session.commit()
            
            # Log registration
            log_audit(f"New user registered: {username}", user.user_id, 'users', user.user_id)
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            print(f"Registration error: {e}")
    
    return render_template('registration.html')


@auth_bp.route('/logout')
def logout():
    """User logout"""
    if current_user.is_authenticated:
        log_audit(f"User logged out: {current_user.username}", current_user.user_id)
    logout_user()
    flash('You have been logged out successfully', 'success')
    return redirect(url_for('main.index'))


@auth_bp.route('/google-callback')
def google_callback():
    """Handle Google OAuth callback (code exchange + userinfo)."""
    try:
        # CSRF check
        state = request.args.get('state')
        if not state or state != session.pop('google_oauth_state', None):
            flash('Invalid login session. Please try again.', 'error')
            return redirect(url_for('auth.login'))

        code = request.args.get('code')
        if not code:
            flash('Google login failed (no code).', 'error')
            return redirect(url_for('auth.login'))

        # Build token request
        import urllib.parse
        import urllib.request
        import json

        client_id = current_app.config.get('GOOGLE_CLIENT_ID')
        client_secret = current_app.config.get('GOOGLE_CLIENT_SECRET')
        redirect_uri = url_for('auth.google_callback', _external=True)

        if not client_id or not client_secret:
            flash('Google sign-in is not configured.', 'error')
            return redirect(url_for('auth.login'))

        token_url = 'https://oauth2.googleapis.com/token'
        token_data = {
            'code': code,
            'client_id': client_id,
            'client_secret': client_secret,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code'
        }
        token_req = urllib.request.Request(
            token_url,
            data=urllib.parse.urlencode(token_data).encode('utf-8'),
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        with urllib.request.urlopen(token_req, timeout=15) as resp:
            token_payload = json.loads(resp.read().decode('utf-8'))

        access_token = token_payload.get('access_token')
        id_token_jwt = token_payload.get('id_token')
        if not access_token and not id_token_jwt:
            flash('Google login failed (no tokens).', 'error')
            return redirect(url_for('auth.login'))

        # Fetch userinfo
        userinfo_url = 'https://www.googleapis.com/oauth2/v3/userinfo'
        userinfo_req = urllib.request.Request(
            userinfo_url,
            headers={'Authorization': f'Bearer {access_token}'}
        )
        with urllib.request.urlopen(userinfo_req, timeout=15) as resp:
            userinfo = json.loads(resp.read().decode('utf-8'))

        google_id = userinfo.get('sub')
        email = (userinfo.get('email') or '').lower()
        name = userinfo.get('name') or (email.split('@')[0] if email else None)
        if not google_id or not email:
            flash('Google login failed (missing profile).', 'error')
            return redirect(url_for('auth.login'))

        # Find or create user
        user = User.query.filter_by(google_id=google_id).first()
        if not user:
            user = User.query.filter_by(email=email).first()
            if user:
                user.google_id = google_id
            else:
                username = (name or email.split('@')[0])
                base_username = username
                counter = 1
                while User.query.filter_by(username=username).first():
                    username = f"{base_username}{counter}"
                    counter += 1
                user = User(
                    username=username,
                    email=email,
                    google_id=google_id,
                    role='customer',
                    status='active'
                )
                db.session.add(user)
                db.session.flush()
                cart = Cart(user_id=user.user_id)
                db.session.add(cart)

        user.last_login = datetime.utcnow()
        db.session.commit()

        login_user(user)
        log_audit(f"User logged in via Google: {user.username}", user.user_id)
        flash('Successfully logged in with Google!', 'success')
        return redirect(url_for('main.index'))

    except Exception as e:
        print(f"Google OAuth error: {e}")
        flash('Google login failed. Please try again.', 'error')
        return redirect(url_for('auth.login'))


@auth_bp.route('/google-login')
def google_login_start():
    """Start Google OAuth by redirecting to Google's authorization endpoint."""
    client_id = current_app.config.get('GOOGLE_CLIENT_ID')
    if not client_id:
        flash('Google sign-in is not configured.', 'error')
        return redirect(url_for('auth.login'))

    import secrets
    import urllib.parse

    state = secrets.token_urlsafe(16)
    session['google_oauth_state'] = state
    redirect_uri = url_for('auth.google_callback', _external=True)

    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'access_type': 'offline',
        'include_granted_scopes': 'true',
        'prompt': 'consent'
    }
    auth_url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(params)
    return redirect(auth_url)


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Handle forgot password request"""
    email = request.form.get('email', '').strip().lower()
    
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    # Always return success to prevent email enumeration
    if user:
        # Generate reset token
        token = secrets.token_urlsafe(32)
        
        # Store token (you'll need to add a password_reset table/field)
        # For now, just log it
        log_audit(f"Password reset requested for: {email}", user.user_id if user else None)
        
        # TODO: Send email with reset link
        # send_reset_email(user.email, token)
    
    return jsonify({
        'success': True, 
        'message': 'If an account exists with that email, a password reset link has been sent.'
    })


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password with token"""
    # TODO: Implement token verification and password reset
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('reset_password.html', token=token)
        
        # Verify token and reset password
        # user = verify_reset_token(token)
        # if user:
        #     user.set_password(password)
        #     db.session.commit()
        #     flash('Password reset successful!', 'success')
        #     return redirect(url_for('auth.login'))
        
        flash('Invalid or expired reset link', 'error')
    
    return render_template('reset_password.html', token=token)

