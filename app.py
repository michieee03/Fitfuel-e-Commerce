"""
FitFuel Flask Application - Main Entry Point
"""
import os
from flask import Flask, redirect, url_for, flash, request
from flask_login import LoginManager
from flask_migrate import Migrate
from models import db, User
from config import config

# Initialize Flask-Login
login_manager = LoginManager()
migrate = Migrate()


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))


def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    # Set static and template folders explicitly
    app = Flask(__name__,
                static_folder='.',  # Serve from root directory
                static_url_path='')  # Remove /static prefix
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Handle unauthorized access - redirect to login instead of 403
    @login_manager.unauthorized_handler
    def unauthorized():
        """Handle unauthorized access - redirect to login page"""
        # Don't flash if already on login page to avoid redirect loops
        if request.endpoint != 'auth.login':
            flash('Please log in to access this page', 'info')
        return redirect(url_for('auth.login'))
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.shop import shop_bp
    from routes.cart import cart_bp
    from routes.profile import profile_bp
    from routes.admin import admin_bp
    from routes.wishlist import wishlist_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(wishlist_bp)
    
    # Create upload folders if they don't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'products'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'profile'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'content'), exist_ok=True)
    
    # Lightweight migration: ensure 'profile_picture', 'full_name', and 'phone' columns exist on 'users'
    # Also ensure 'payment_status' and 'payment_reference' columns exist on 'orders'
    with app.app_context():
        try:
            inspector = db.inspect(db.engine)
            
            # Migrate users table
            user_columns = [col['name'] for col in inspector.get_columns('users')]
            with db.engine.begin() as conn:
                if 'profile_picture' not in user_columns:
                    conn.execute(db.text("ALTER TABLE users ADD COLUMN profile_picture VARCHAR(255)"))
                if 'full_name' not in user_columns:
                    conn.execute(db.text("ALTER TABLE users ADD COLUMN full_name VARCHAR(150)"))
                if 'phone' not in user_columns:
                    conn.execute(db.text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
            
            # Migrate orders table
            try:
                order_columns = [col['name'] for col in inspector.get_columns('orders')]
                with db.engine.begin() as conn:
                    if 'payment_status' not in order_columns:
                        conn.execute(db.text("ALTER TABLE orders ADD COLUMN payment_status VARCHAR(50) DEFAULT 'pending'"))
                    if 'payment_reference' not in order_columns:
                        conn.execute(db.text("ALTER TABLE orders ADD COLUMN payment_reference VARCHAR(255)"))
            except Exception as e:
                print(f"Orders table migration warning: {e}")
                
        except Exception as e:
            # Ignore if not applicable (e.g., already exists or DB backend differences)
            print(f"Migration warning: {e}")
            pass
    
    # Context processor for global template variables
    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        from datetime import datetime
        cart_count = 0
        try:
            if current_user.is_authenticated:
                if hasattr(current_user, 'cart') and current_user.cart:
                    try:
                        cart_count = sum(item.quantity for item in current_user.cart.cart_items)
                    except Exception:
                        cart_count = 0
        except Exception:
            # If there's an error accessing current_user, set default values
            cart_count = 0
        return dict(cart_count=cart_count, current_year=datetime.now().year)
    
    # Custom template filters
    @app.template_filter('from_json')
    def from_json_filter(value):
        """Parse JSON string to Python object"""
        if not value:
            return []
        if isinstance(value, str):
            import json
            try:
                return json.loads(value)
            except:
                return [value]
        return value
    
    # Add built-in functions to Jinja2 templates
    app.jinja_env.globals.update(min=min, max=max)
    
    return app


if __name__ == '__main__':
    app = create_app()
    # Run without reloader to avoid macOS permission issues
    print("\n" + "="*60)
    print("🎉 FitFuel Application Starting!")
    print("="*60)
    print("📍 Server URL: http://localhost:5000")
    print("🔐 Admin Login: http://localhost:5000/login")
    print("   Username: admin | Password: admin123")
    print("🛍️  Shop: http://localhost:5000/shop")
    print("💻 Admin Dashboard: http://localhost:5000/admin/dashboard")
    print("="*60)
    print("Press CTRL+C to stop the server\n")
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)

