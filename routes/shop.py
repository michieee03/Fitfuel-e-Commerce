"""
Shop Routes - Product Listing, Search, Filtering
"""
from flask import Blueprint, render_template, request
from flask_login import current_user
from models import db, Product, Category, Subcategory
from sqlalchemy import or_, desc

shop_bp = Blueprint('shop', __name__)


@shop_bp.route('/shop')
def shop():
    """Shop page with product listing, search, and filters"""
    # Get query parameters
    search_query = request.args.get('search', '').strip()
    category_id = request.args.get('category', type=int)
    subcategory_id = request.args.get('subcategory', type=int)
    sort_by = request.args.get('sort', 'newest')
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Build query
    query = Product.query.filter(Product.status == 'active')
    
    # Apply search filter
    if search_query:
        query = query.filter(
            or_(
                Product.name.ilike(f'%{search_query}%'),
                Product.description.ilike(f'%{search_query}%')
            )
        )
    
    # Apply category filter
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    # Apply subcategory filter
    if subcategory_id:
        query = query.filter(Product.subcategory_id == subcategory_id)
    
    # Apply sorting
    if sort_by == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort_by == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort_by == 'name':
        query = query.order_by(Product.name.asc())
    elif sort_by == 'popular':
        query = query.order_by(desc(Product.is_popular), desc(Product.created_at))
    else:  # newest
        query = query.order_by(desc(Product.created_at))
    
    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    products = pagination.items
    
    # Get all categories for filter sidebar
    categories = Category.query.all()
    
    # Get subcategories if category is selected
    subcategories = []
    if category_id:
        subcategories = Subcategory.query.filter_by(category_id=category_id).all()
    
    return render_template('shop.html',
                         products=products,
                         pagination=pagination,
                         categories=categories,
                         subcategories=subcategories,
                         search_query=search_query,
                         selected_category=category_id,
                         selected_subcategory=subcategory_id,
                         sort_by=sort_by)

