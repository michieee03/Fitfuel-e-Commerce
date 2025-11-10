"""
Wishlist Routes - Add to Wishlist, Remove from Wishlist, View Wishlist
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Wishlist, Product
from datetime import datetime

wishlist_bp = Blueprint('wishlist', __name__)


@wishlist_bp.route('/wishlist')
@login_required
def view_wishlist():
    """View user's wishlist"""
    wishlist_items = Wishlist.query.filter_by(user_id=current_user.user_id)\
        .order_by(Wishlist.created_at.desc()).all()
    
    return render_template('wishlist.html', wishlist_items=wishlist_items)


@wishlist_bp.route('/wishlist/add', methods=['POST'])
@login_required
def add_to_wishlist():
    """Add product to wishlist"""
    try:
        data = request.get_json() if request.is_json else request.form
        product_id = data.get('product_id', type=int)
        
        if not product_id:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        # Check if product exists
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'success': False, 'message': 'Product not found'}), 404
        
        # Check if already in wishlist
        existing = Wishlist.query.filter_by(
            user_id=current_user.user_id,
            product_id=product_id
        ).first()
        
        if existing:
            return jsonify({'success': False, 'message': 'Already in wishlist'}), 400
        
        # Add to wishlist
        wishlist_item = Wishlist(
            user_id=current_user.user_id,
            product_id=product_id
        )
        db.session.add(wishlist_item)
        db.session.commit()
        
        # Get updated wishlist count
        wishlist_count = Wishlist.query.filter_by(user_id=current_user.user_id).count()
        
        return jsonify({
            'success': True,
            'message': 'Added to wishlist',
            'wishlist_count': wishlist_count
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error adding to wishlist: {str(e)}")
        return jsonify({'success': False, 'message': 'Error adding to wishlist'}), 500


@wishlist_bp.route('/wishlist/remove', methods=['POST'])
@login_required
def remove_from_wishlist():
    """Remove product from wishlist"""
    try:
        data = request.get_json() if request.is_json else request.form
        wishlist_id = data.get('wishlist_id', type=int)
        product_id = data.get('product_id', type=int)
        
        # Find wishlist item
        if wishlist_id:
            wishlist_item = Wishlist.query.filter_by(
                wishlist_id=wishlist_id,
                user_id=current_user.user_id
            ).first()
        elif product_id:
            wishlist_item = Wishlist.query.filter_by(
                product_id=product_id,
                user_id=current_user.user_id
            ).first()
        else:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        if not wishlist_item:
            return jsonify({'success': False, 'message': 'Item not found'}), 404
        
        db.session.delete(wishlist_item)
        db.session.commit()
        
        # Get updated wishlist count
        wishlist_count = Wishlist.query.filter_by(user_id=current_user.user_id).count()
        
        return jsonify({
            'success': True,
            'message': 'Removed from wishlist',
            'wishlist_count': wishlist_count
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error removing from wishlist: {str(e)}")
        return jsonify({'success': False, 'message': 'Error removing from wishlist'}), 500


@wishlist_bp.route('/wishlist/toggle', methods=['POST'])
@login_required
def toggle_wishlist():
    """Toggle product in wishlist (add if not present, remove if present)"""
    try:
        data = request.get_json() if request.is_json else request.form
        product_id = data.get('product_id', type=int)
        
        if not product_id:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        # Check if already in wishlist
        existing = Wishlist.query.filter_by(
            user_id=current_user.user_id,
            product_id=product_id
        ).first()
        
        if existing:
            # Remove from wishlist
            db.session.delete(existing)
            db.session.commit()
            in_wishlist = False
            message = 'Removed from wishlist'
        else:
            # Add to wishlist
            wishlist_item = Wishlist(
                user_id=current_user.user_id,
                product_id=product_id
            )
            db.session.add(wishlist_item)
            db.session.commit()
            in_wishlist = True
            message = 'Added to wishlist'
        
        # Get updated wishlist count
        wishlist_count = Wishlist.query.filter_by(user_id=current_user.user_id).count()
        
        return jsonify({
            'success': True,
            'message': message,
            'in_wishlist': in_wishlist,
            'wishlist_count': wishlist_count
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error toggling wishlist: {str(e)}")
        return jsonify({'success': False, 'message': 'Error updating wishlist'}), 500


@wishlist_bp.route('/wishlist/check/<int:product_id>')
@login_required
def check_wishlist(product_id):
    """Check if product is in wishlist"""
    in_wishlist = Wishlist.query.filter_by(
        user_id=current_user.user_id,
        product_id=product_id
    ).first() is not None
    
    return jsonify({
        'in_wishlist': in_wishlist
    })

