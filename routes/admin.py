"""
Admin Routes - Dashboard, Products, Orders, Users, Inventory, Content Management
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models import db, User, Product, Order, OrderItem, Category, Subcategory, Content, Inventory, AuditTrail
from sqlalchemy import func, desc
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('You do not have permission to access this page', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    try:
        # Total statistics
        total_users = User.query.filter_by(role='customer').count()
        total_products = Product.query.filter_by(status='active').count()
        total_orders = Order.query.count()
        
        # Revenue statistics
        total_revenue = db.session.query(func.sum(Order.total_amount))\
            .filter(Order.status.in_(['delivered', 'shipped', 'processing'])).scalar() or 0
        
        # Recent orders
        recent_orders = Order.query.order_by(desc(Order.created_at)).limit(10).all()
        
        # Low stock products
        low_stock_products = Product.query.filter(
            Product.stock < 10,
            Product.status == 'active'
        ).all()
        
        # Orders by status
        orders_by_status = db.session.query(
            Order.status,
            func.count(Order.order_id).label('count')
        ).group_by(Order.status).all()
        
        # Monthly revenue (last 6 months)
        six_months_ago = datetime.utcnow() - timedelta(days=180)
        monthly_revenue = db.session.query(
            func.strftime('%Y-%m', Order.created_at).label('month'),
            func.sum(Order.total_amount).label('revenue')
        ).filter(
            Order.created_at >= six_months_ago,
            Order.status.in_(['delivered', 'shipped', 'processing'])
        ).group_by('month').all()
        
        return render_template('admin/dashboard.html',
                             total_users=total_users,
                             total_products=total_products,
                             total_orders=total_orders,
                             total_revenue=float(total_revenue) if total_revenue else 0.0,
                             recent_orders=recent_orders,
                             low_stock_products=low_stock_products,
                             orders_by_status=dict(orders_by_status),
                             monthly_revenue=monthly_revenue)
    except Exception as e:
        print(f"Dashboard error: {e}")
        import traceback
        traceback.print_exc()
        flash('Error loading dashboard', 'error')
        # Render with default values to avoid template errors
        return render_template('admin/dashboard.html',
                             total_users=0,
                             total_products=0,
                             total_orders=0,
                             total_revenue=0.0,
                             recent_orders=[],
                             low_stock_products=[],
                             orders_by_status={},
                             monthly_revenue=[])


@admin_bp.route('/products')
@login_required
@admin_required
def products():
    """Product management"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = Product.query.order_by(desc(Product.created_at))\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    categories = Category.query.all()
    
    return render_template('admin/product.html',
                         products=pagination.items,
                         pagination=pagination,
                         categories=categories)


@admin_bp.route('/product/add', methods=['POST'])
@login_required
@admin_required
def add_product():
    """Add new product"""
    try:
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price', type=float)
        category_id = request.form.get('category_id', type=int)
        subcategory_id = request.form.get('subcategory_id', type=int) or None
        stock = request.form.get('stock', 0, type=int)
        
        # Handle image uploads
        images = []
        if 'images' in request.files:
            files = request.files.getlist('images')
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    timestamp = int(datetime.now().timestamp())
                    name_part, ext = os.path.splitext(filename)
                    filename = f"prod_{timestamp}_{name_part[:20]}{ext}"
                    
                    from flask import current_app
                    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'products', filename)
                    file.save(upload_path)
                    images.append(f'uploads/products/{filename}')
        
        product = Product(
            name=name,
            description=description,
            price=price,
            category_id=category_id,
            subcategory_id=subcategory_id,
            stock=stock,
            images=json.dumps(images) if images else None,
            status='active'
        )
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        print(f"Add product error: {e}")
        flash('Failed to add product', 'error')
    
    return redirect(url_for('admin.products'))


@admin_bp.route('/product/update/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def update_product(product_id):
    """Update product"""
    try:
        product = Product.query.get_or_404(product_id)
        
        product.name = request.form.get('name', product.name)
        product.description = request.form.get('description', product.description)
        product.price = request.form.get('price', product.price, type=float)
        product.category_id = request.form.get('category_id', product.category_id, type=int)
        product.subcategory_id = request.form.get('subcategory_id', type=int) or None
        product.stock = request.form.get('stock', product.stock, type=int)
        product.status = request.form.get('status', product.status)
        
        # Handle image uploads if provided
        if 'images' in request.files:
            files = request.files.getlist('images')
            if files and files[0].filename:
                images = []
                for file in files:
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        timestamp = int(datetime.now().timestamp())
                        name_part, ext = os.path.splitext(filename)
                        filename = f"prod_{timestamp}_{name_part[:20]}{ext}"
                        
                        from flask import current_app
                        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'products', filename)
                        file.save(upload_path)
                        images.append(f'uploads/products/{filename}')
                
                if images:
                    product.images = json.dumps(images)
        
        db.session.commit()
        flash('Product updated successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        print(f"Update product error: {e}")
        flash('Failed to update product', 'error')
    
    return redirect(url_for('admin.products'))


@admin_bp.route('/product/edit/<int:product_id>')
@login_required
@admin_required
def edit_product(product_id):
    """Render product edit page"""
    product = Product.query.get_or_404(product_id)
    categories = Category.query.all()
    # Images may be JSON string
    images = []
    try:
        if product.images:
            images = json.loads(product.images) if isinstance(product.images, str) else product.images
    except Exception:
        images = []
    return render_template('admin/product_edit.html', product=product, categories=categories, images=images or [])


@admin_bp.route('/product/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    """Delete product (soft delete by setting status to inactive)"""
    try:
        product = Product.query.get_or_404(product_id)
        product.status = 'inactive'
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Product deleted'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to delete product'}), 500


@admin_bp.route('/orders')
@login_required
@admin_required
def orders():
    """Order management"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status')
    per_page = 20
    
    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    pagination = query.order_by(desc(Order.created_at))\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/orders.html',
                         orders=pagination.items,
                         pagination=pagination,
                         status_filter=status_filter)


@admin_bp.route('/order/view/<int:order_id>')
@login_required
@admin_required
def view_order(order_id):
    """View order details"""
    order = Order.query.get_or_404(order_id)
    return render_template('admin/view_order.html', order=order)


@admin_bp.route('/order/update-status/<int:order_id>', methods=['POST'])
@login_required
@admin_required
def update_order_status(order_id):
    """Update order status"""
    try:
        order = Order.query.get_or_404(order_id)
        new_status = request.form.get('status')
        
        if new_status in ['pending', 'processing', 'shipped', 'delivered', 'cancelled', 'returned', 'refunded']:
            order.status = new_status
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Order status updated'})
        else:
            return jsonify({'success': False, 'message': 'Invalid status'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to update status'}), 500


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """User management"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = User.query.order_by(desc(User.created_at))\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/users.html',
                         users=pagination.items,
                         pagination=pagination)


@admin_bp.route('/user/update-status/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def update_user_status(user_id):
    """Update user status"""
    try:
        user = User.query.get_or_404(user_id)
        new_status = request.form.get('status')
        
        if new_status in ['active', 'inactive', 'suspended']:
            user.status = new_status
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'User status updated'})
        else:
            return jsonify({'success': False, 'message': 'Invalid status'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to update status'}), 500


@admin_bp.route('/inventory')
@login_required
@admin_required
def inventory():
    """Inventory management"""
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    # Get products with their inventory logs
    pagination = Product.query.order_by(Product.name)\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/inventory.html',
                         products=pagination.items,
                         pagination=pagination)


@admin_bp.route('/inventory/adjust', methods=['POST'])
@login_required
@admin_required
def adjust_inventory():
    """Adjust product inventory"""
    try:
        product_id = request.form.get('product_id', type=int)
        change_type = request.form.get('change_type')
        quantity = request.form.get('quantity', type=int)
        
        product = Product.query.get_or_404(product_id)
        
        if change_type == 'stock_in':
            product.stock += quantity
        elif change_type == 'stock_out':
            product.stock -= quantity
        elif change_type == 'adjustment':
            product.stock = quantity
        
        # Log inventory change
        inventory_log = Inventory(
            product_id=product_id,
            change_type=change_type,
            quantity=quantity,
            created_by=current_user.user_id
        )
        db.session.add(inventory_log)
        
        db.session.commit()
        
        return jsonify({'success': True, 'new_stock': product.stock})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to adjust inventory'}), 500


@admin_bp.route('/content')
@login_required
@admin_required
def content():
    """Content management (CMS)"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = Content.query.order_by(desc(Content.updated_at))\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/content.html',
                         contents=pagination.items,
                         pagination=pagination)


@admin_bp.route('/content/add', methods=['POST'])
@login_required
@admin_required
def add_content():
    """Add new content"""
    try:
        content = Content(
            type=request.form.get('type'),
            title=request.form.get('title'),
            description=request.form.get('description'),
            short_description=request.form.get('short_description'),
            placement=request.form.get('placement'),
            status=request.form.get('status', 'draft'),
            created_by=current_user.user_id
        )
        
        # Handle image upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                timestamp = int(datetime.now().timestamp())
                name_part, ext = os.path.splitext(filename)
                filename = f"content_{timestamp}_{name_part[:20]}{ext}"
                
                from flask import current_app
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'content', filename)
                file.save(upload_path)
                content.image = f'uploads/content/{filename}'
                content.image_path = f'uploads/content/{filename}'
        
        if content.status == 'published':
            content.published_at = datetime.utcnow()
        
        db.session.add(content)
        db.session.commit()
        
        flash('Content added successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        print(f"Add content error: {e}")
        flash('Failed to add content', 'error')
    
    return redirect(url_for('admin.content'))


@admin_bp.route('/audit-logs')
@login_required
@admin_required
def audit_logs():
    """View audit trail"""
    page = request.args.get('page', 1, type=int)
    per_page = 50
    
    pagination = AuditTrail.query.order_by(desc(AuditTrail.timestamp))\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('admin/audit_logs.html',
                         logs=pagination.items,
                         pagination=pagination)

