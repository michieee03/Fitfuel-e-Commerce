"""
Profile Routes - User Profile, Orders, Addresses, Settings
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User, Order, ShippingAddress, Review
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from philippines_locations import get_all_provinces, get_cities_by_province

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    try:
        # Get user with safe attribute access
        user = current_user
        
        # Ensure user has full_name and phone attributes (in case migration hasn't run)
        # Use getattr with default None to avoid AttributeError
        try:
            full_name = getattr(user, 'full_name', None)
            phone = getattr(user, 'phone', None)
        except Exception:
            full_name = None
            phone = None
        
        # Refresh user from database to ensure we have latest data
        try:
            db.session.refresh(user)
        except Exception:
            pass
        
        print(f"Loading profile for user: {user.username} (ID: {user.user_id})")
        return render_template('profile.html', user=user)
    except Exception as e:
        print(f"Profile page error: {e}")
        import traceback
        traceback.print_exc()
        flash(f'Error loading profile page: {str(e)}', 'error')
        # Instead of redirecting, try to show a simple error page
        try:
            return f'<h1>Error loading profile</h1><p>{str(e)}</p><a href="/">Go Home</a>', 500
        except:
            return redirect(url_for('main.index'))


@profile_bp.route('/profile-edit', methods=['GET', 'POST'])
@login_required
def profile_edit():
    """Edit user profile"""
    if request.method == 'POST':
        try:
            current_user.username = request.form.get('username', current_user.username)
            current_user.email = request.form.get('email', current_user.email)
            current_user.full_name = request.form.get('full_name', current_user.full_name)
            current_user.phone = request.form.get('phone', current_user.phone)
            
            # Handle profile picture upload
            if 'profile_picture' in request.files:
                file = request.files['profile_picture']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    # Add timestamp to filename
                    name, ext = os.path.splitext(filename)
                    filename = f"u{current_user.user_id}_{int(datetime.now().timestamp())}_{name[:8]}{ext}"
                    
                    from flask import current_app
                    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'profile', filename)
                    file.save(upload_path)
                    
                    # Store relative path on user
                    current_user.profile_picture = f'uploads/profile/{filename}'
            
            db.session.commit()
            flash('Profile updated successfully', 'success')
            return redirect(url_for('profile.profile'))
            
        except Exception as e:
            db.session.rollback()
            print(f"Profile update error: {e}")
            flash('Failed to update profile', 'error')
    
    return render_template('profile_edit.html', user=current_user)


@profile_bp.route('/settings', methods=['GET'])
@login_required
def settings():
    """Account settings landing page"""
    return render_template('settings.html', user=current_user)


@profile_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not all([current_password, new_password, confirm_password]):
        flash('Please fill in all fields', 'error')
        return redirect(url_for('profile.profile'))
    
    if not current_user.check_password(current_password):
        flash('Current password is incorrect', 'error')
        return redirect(url_for('profile.profile'))
    
    if new_password != confirm_password:
        flash('New passwords do not match', 'error')
        return redirect(url_for('profile.profile'))
    
    if len(new_password) < 8:
        flash('Password must be at least 8 characters', 'error')
        return redirect(url_for('profile.profile'))
    
    try:
        current_user.set_password(new_password)
        db.session.commit()
        flash('Password changed successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Failed to change password', 'error')
    
    return redirect(url_for('profile.profile'))


@profile_bp.route('/my-orders')
@login_required
def my_orders():
    """User's order history"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    pagination = Order.query.filter_by(user_id=current_user.user_id)\
        .order_by(Order.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    orders = pagination.items
    
    return render_template('my_orders.html', 
                         orders=orders,
                         pagination=pagination)


@profile_bp.route('/order/<int:order_id>/review', methods=['GET', 'POST'])
@login_required
def review_order(order_id):
    """Create product reviews for a delivered order"""
    order = Order.query.filter_by(order_id=order_id, user_id=current_user.user_id).first_or_404()
    if order.status != 'delivered':
        flash('You can only review delivered orders.', 'error')
        return redirect(url_for('profile.my_orders'))
    
    # Guard: prevent duplicate submission for the same order by this user
    already_reviewed = Review.query.filter_by(order_id=order_id, user_id=current_user.user_id).count() > 0
    
    if request.method == 'POST':
        if already_reviewed:
            flash('You already submitted a review for this order.', 'info')
            return redirect(url_for('profile.my_orders'))
        try:
            created_any = False
            for item in order.order_items.all():
                rating_key = f'rating_{item.product_id}'
                comment_key = f'comment_{item.product_id}'
                rating = request.form.get(rating_key, type=int)
                comment = request.form.get(comment_key, '').strip()
                if rating and 1 <= rating <= 5:
                    review = Review(
                        user_id=current_user.user_id,
                        product_id=item.product_id,
                        order_id=order.order_id,
                        rating=rating,
                        comment=comment
                    )
                    db.session.add(review)
                    created_any = True
            if created_any:
                db.session.commit()
                flash('Thank you for your review!', 'success')
            else:
                flash('Please rate at least one item.', 'error')
            return redirect(url_for('profile.my_orders'))
        except Exception as e:
            db.session.rollback()
            print(f"Review submit error: {e}")
            flash('Failed to submit review', 'error')
            return redirect(url_for('profile.my_orders'))
    
    return render_template('review.html', order=order, already_reviewed=already_reviewed)


@profile_bp.route('/order-details/<int:order_id>')
@login_required
def order_details(order_id):
    """View order details"""
    order = Order.query.filter_by(
        order_id=order_id,
        user_id=current_user.user_id
    ).first_or_404()
    
    return render_template('order_details.html', order=order)


@profile_bp.route('/addresses')
@login_required
def addresses():
    """User's shipping addresses"""
    addresses = current_user.shipping_addresses.all()
    return render_template('addresses.html', addresses=addresses)


@profile_bp.route('/save-address', methods=['POST'])
@login_required
def save_address():
    """Save new or update existing address"""
    try:
        address_id = request.form.get('address_id', type=int)
        
        if address_id:
            # Update existing
            address = ShippingAddress.query.filter_by(
                address_id=address_id,
                user_id=current_user.user_id
            ).first_or_404()
        else:
            # Create new
            address = ShippingAddress(user_id=current_user.user_id)
            db.session.add(address)
        
        address.full_name = request.form.get('full_name')
        address.phone = request.form.get('phone')
        address.address_line1 = request.form.get('address_line1')
        address.address_line2 = request.form.get('address_line2', '')
        address.city = request.form.get('city')
        address.state = request.form.get('state')
        address.postal_code = request.form.get('postal_code')
        address.country = request.form.get('country', 'Philippines')
        
        # Handle default address
        is_default = request.form.get('is_default') == 'on'
        if is_default:
            # Remove default from other addresses
            ShippingAddress.query.filter_by(
                user_id=current_user.user_id,
                is_default=True
            ).update({'is_default': False})
            address.is_default = True
        
        db.session.commit()
        flash('Address saved successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        print(f"Save address error: {e}")
        flash('Failed to save address', 'error')
    
    return redirect(url_for('profile.addresses'))


@profile_bp.route('/delete-address', methods=['POST'])
@login_required
def delete_address():
    """Delete shipping address"""
    try:
        address_id = request.form.get('address_id', type=int)
        
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first_or_404()
        
        db.session.delete(address)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Address deleted'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Delete address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to delete address'}), 500


@profile_bp.route('/set-default-address', methods=['POST'])
@login_required
def set_default_address():
    """Set default shipping address"""
    try:
        address_id = request.form.get('address_id', type=int)
        
        # Remove default from all addresses
        ShippingAddress.query.filter_by(
            user_id=current_user.user_id,
            is_default=True
        ).update({'is_default': False})
        
        # Set new default
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first_or_404()
        
        address.is_default = True
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Default address updated'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Set default address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to update default address'}), 500


# ============================================================================
# ADDRESS API - RESTful endpoints
# ============================================================================

@profile_bp.route('/api/addresses', methods=['GET'])
@login_required
def api_get_addresses():
    """API: Get all user addresses"""
    try:
        addresses = current_user.shipping_addresses.all()
        addresses_data = []
        
        for addr in addresses:
            addresses_data.append({
                'address_id': addr.address_id,
                'full_name': addr.full_name,
                'phone': addr.phone,
                'address_line1': addr.address_line1,
                'address_line2': addr.address_line2,
                'city': addr.city,
                'province': addr.state,  # Model field is 'state'
                'postal_code': addr.postal_code,
                'country': addr.country,
                'is_default': addr.is_default,
                'created_at': addr.created_at.isoformat() if addr.created_at else None
            })
        
        return jsonify({
            'success': True,
            'addresses': addresses_data,
            'count': len(addresses_data)
        })
    except Exception as e:
        print(f"API get addresses error: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch addresses'}), 500


@profile_bp.route('/api/addresses/<int:address_id>', methods=['GET'])
@login_required
def api_get_address(address_id):
    """API: Get specific address"""
    try:
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first()
        
        if not address:
            return jsonify({'success': False, 'message': 'Address not found'}), 404
        
        return jsonify({
            'success': True,
            'address': {
                'address_id': address.address_id,
                'full_name': address.full_name,
                'phone': address.phone,
                'address_line1': address.address_line1,
                'address_line2': address.address_line2,
                'city': address.city,
                'province': address.state,  # Model field is 'state'
                'postal_code': address.postal_code,
                'country': address.country,
                'is_default': address.is_default,
                'created_at': address.created_at.isoformat() if address.created_at else None
            }
        })
    except Exception as e:
        print(f"API get address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch address'}), 500


@profile_bp.route('/api/addresses', methods=['POST'])
@login_required
def api_create_address():
    """API: Create new address"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['full_name', 'phone', 'address_line1', 'city', 'province', 'postal_code', 'country']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'message': f'{field} is required'}), 400
        
        # If this is the first address or marked as default, set as default
        is_default = data.get('is_default', False)
        if current_user.shipping_addresses.count() == 0:
            is_default = True
        
        # If setting as default, remove default from other addresses
        if is_default:
            ShippingAddress.query.filter_by(
                user_id=current_user.user_id,
                is_default=True
            ).update({'is_default': False})
        
        # Create new address
        address = ShippingAddress(
            user_id=current_user.user_id,
            full_name=data['full_name'],
            phone=data['phone'],
            address_line1=data['address_line1'],
            address_line2=data.get('address_line2', ''),
            city=data['city'],
            state=data['province'],  # Model uses 'state' field
            postal_code=data['postal_code'],
            country=data['country'],
            is_default=is_default
        )
        
        db.session.add(address)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Address created successfully',
            'address': {
                'address_id': address.address_id,
                'full_name': address.full_name,
                'phone': address.phone,
                'address_line1': address.address_line1,
                'address_line2': address.address_line2,
                'city': address.city,
                'province': address.state,  # Model field is 'state'
                'postal_code': address.postal_code,
                'country': address.country,
                'is_default': address.is_default
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"API create address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to create address'}), 500


@profile_bp.route('/api/addresses/<int:address_id>', methods=['PUT'])
@login_required
def api_update_address(address_id):
    """API: Update existing address"""
    try:
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first()
        
        if not address:
            return jsonify({'success': False, 'message': 'Address not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'full_name' in data:
            address.full_name = data['full_name']
        if 'phone' in data:
            address.phone = data['phone']
        if 'address_line1' in data:
            address.address_line1 = data['address_line1']
        if 'address_line2' in data:
            address.address_line2 = data['address_line2']
        if 'city' in data:
            address.city = data['city']
        if 'province' in data:
            address.state = data['province']  # Model uses 'state' field
        if 'postal_code' in data:
            address.postal_code = data['postal_code']
        if 'country' in data:
            address.country = data['country']
        
        # Handle default status
        if 'is_default' in data and data['is_default']:
            ShippingAddress.query.filter_by(
                user_id=current_user.user_id,
                is_default=True
            ).update({'is_default': False})
            address.is_default = True
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Address updated successfully',
            'address': {
                'address_id': address.address_id,
                'full_name': address.full_name,
                'phone': address.phone,
                'address_line1': address.address_line1,
                'address_line2': address.address_line2,
                'city': address.city,
                'province': address.state,  # Model field is 'state'
                'postal_code': address.postal_code,
                'country': address.country,
                'is_default': address.is_default
            }
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"API update address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to update address'}), 500


@profile_bp.route('/api/addresses/<int:address_id>', methods=['DELETE'])
@login_required
def api_delete_address(address_id):
    """API: Delete address"""
    try:
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first()
        
        if not address:
            return jsonify({'success': False, 'message': 'Address not found'}), 404
        
        was_default = address.is_default
        db.session.delete(address)
        db.session.commit()
        
        # If deleted address was default, set another as default
        if was_default:
            first_address = current_user.shipping_addresses.first()
            if first_address:
                first_address.is_default = True
                db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Address deleted successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"API delete address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to delete address'}), 500


@profile_bp.route('/api/addresses/<int:address_id>/set-default', methods=['POST'])
@login_required
def api_set_default_address(address_id):
    """API: Set address as default"""
    try:
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first()
        
        if not address:
            return jsonify({'success': False, 'message': 'Address not found'}), 404
        
        # Remove default from all addresses
        ShippingAddress.query.filter_by(
            user_id=current_user.user_id,
            is_default=True
        ).update({'is_default': False})
        
        # Set new default
        address.is_default = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Default address updated successfully',
            'address_id': address.address_id
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"API set default address error: {e}")
        return jsonify({'success': False, 'message': 'Failed to set default address'}), 500


@profile_bp.route('/api/addresses/validate', methods=['POST'])
@login_required
def api_validate_address():
    """API: Validate address data"""
    try:
        data = request.get_json()
        errors = []
        
        # Validation rules
        if not data.get('full_name') or len(data['full_name']) < 2:
            errors.append('Full name must be at least 2 characters')
        
        if not data.get('phone') or len(data['phone']) < 10:
            errors.append('Please enter a valid phone number')
        
        if not data.get('address_line1') or len(data['address_line1']) < 5:
            errors.append('Address must be at least 5 characters')
        
        if not data.get('city'):
            errors.append('City is required')
        
        if not data.get('province'):
            errors.append('Province is required')
        
        if not data.get('postal_code') or len(data['postal_code']) < 4:
            errors.append('Please enter a valid postal code')
        
        if not data.get('country'):
            errors.append('Country is required')
        
        if errors:
            return jsonify({
                'success': False,
                'valid': False,
                'errors': errors
            }), 400
        
        return jsonify({
            'success': True,
            'valid': True,
            'message': 'Address is valid'
        })
        
    except Exception as e:
        print(f"API validate address error: {e}")
        return jsonify({'success': False, 'message': 'Validation failed'}), 500


@profile_bp.route('/api/locations/provinces', methods=['GET'])
@login_required
def api_get_provinces():
    """API: Get all Philippine provinces"""
    try:
        provinces = get_all_provinces()
        return jsonify({
            'success': True,
            'provinces': provinces
        })
    except Exception as e:
        print(f"API get provinces error: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch provinces'}), 500


@profile_bp.route('/api/locations/cities/<province>', methods=['GET'])
@login_required
def api_get_cities(province):
    """API: Get cities for a specific province"""
    try:
        cities = get_cities_by_province(province)
        return jsonify({
            'success': True,
            'province': province,
            'cities': cities
        })
    except Exception as e:
        print(f"API get cities error: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch cities'}), 500

