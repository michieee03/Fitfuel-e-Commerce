"""
Main Routes - Homepage, Product Details, API Test
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from models import db, Product, Content, Order, OrderItem, Review
from sqlalchemy import func, desc, or_
from datetime import datetime

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Homepage with hero banners and best selling products"""
    # Redirect admin users to dashboard (only if authenticated)
    try:
        if current_user.is_authenticated and current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
    except Exception:
        # If there's an error accessing current_user, continue normally
        pass
    
    # Fetch hero banners
    hero_banners = []
    try:
        # Primary: homepage content with hero placement
        hero_banners = Content.query.filter(
            Content.status == 'published',
            Content.type.in_(['homepage', 'banner']),
            or_(Content.schedule_start.is_(None), Content.schedule_start <= datetime.utcnow()),
            or_(Content.schedule_end.is_(None), Content.schedule_end >= datetime.utcnow())
        ).order_by(desc(Content.updated_at)).limit(10).all()
        
        # Fallback to default banner
        if not hero_banners:
            # Create a default banner object for display
            class DefaultBanner:
                content_id = 0
                title = 'Built to Move'
                short_description = 'Gear up for your best session yet'
                description = None
                image_path = 'img/carousel/C1.png'
            hero_banners = [DefaultBanner()]
    except Exception as e:
        print(f"Error fetching hero banners: {e}")
        hero_banners = []
    
    # Fetch best selling products
    best_selling_products = []
    try:
        best_selling_query = db.session.query(
            Product,
            func.coalesce(func.sum(OrderItem.quantity), 0).label('total_sold')
        ).outerjoin(
            OrderItem, Product.product_id == OrderItem.product_id
        ).outerjoin(
            Order, (OrderItem.order_id == Order.order_id) & 
            (Order.status.in_(['delivered', 'shipped', 'processing']))
        ).filter(
            Product.status == 'active'
        ).group_by(Product.product_id).order_by(
            desc('total_sold'),
            desc(Product.is_best_seller),
            desc(Product.is_popular),
            desc(Product.created_at)
        ).limit(12).all()
        
        for product, total_sold in best_selling_query:
            best_selling_products.append({
                'product': product,
                'total_sold': total_sold
            })
    except Exception as e:
        print(f"Error fetching best selling products: {e}")
    
    return render_template('index.html', 
                         hero_banners=hero_banners,
                         best_selling_products=best_selling_products)


@main_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)
    
    # Get related products from same category
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.product_id != product_id,
        Product.status == 'active'
    ).limit(4).all()
    
    # Reviews and rating summary (guard if table missing)
    reviews = []
    avg_rating = None
    review_count = 0
    try:
        # latest 20 reviews to display
        reviews = Review.query.filter_by(product_id=product_id).order_by(desc(Review.created_at)).limit(20).all()
        # aggregate across all reviews for this product for accuracy
        agg = db.session.query(func.coalesce(func.avg(Review.rating), 0), func.count(Review.review_id)) \
            .filter(Review.product_id == product_id).first()
        if agg:
            avg_rating = float(agg[0]) if agg[1] > 0 else None
            review_count = int(agg[1])
    except Exception as e:
        # Safe fallback when reviews table isn't created yet
        reviews = []
    
    return render_template('product.html', 
                         product=product,
                         related_products=related_products,
                         reviews=reviews,
                         avg_rating=avg_rating,
                         review_count=review_count)


@main_bp.route('/product/<int:product_id>/review', methods=['POST'])
@login_required
def submit_product_review(product_id):
    """Submit a review from the product detail page"""
    product = Product.query.get_or_404(product_id)
    try:
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment', '').strip()
        if not rating or rating < 1 or rating > 5:
            flash('Please select a rating between 1 and 5.', 'error')
            return redirect(url_for('main.product_detail', product_id=product_id))
        # Upsert: if user already reviewed this product, update it
        existing = Review.query.filter_by(user_id=current_user.user_id, product_id=product.product_id).first()
        if existing:
            existing.rating = rating
            existing.comment = comment
        else:
            review = Review(
                user_id=current_user.user_id,
                product_id=product.product_id,
                order_id=0,
                rating=rating,
                comment=comment
            )
            db.session.add(review)
        db.session.commit()
        flash('Thanks for your review!', 'success')
    except Exception as e:
        db.session.rollback()
        print(f"Submit product review error: {e}")
        flash('Failed to submit review.', 'error')
    return redirect(url_for('main.product_detail', product_id=product_id))


@main_bp.route('/api-test')
@login_required
def api_test():
    """API Test Console - Test all address API endpoints"""
    return render_template('api_test.html')

