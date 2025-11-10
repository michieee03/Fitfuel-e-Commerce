"""
Cart Routes - Add to Cart, Update Cart, Remove from Cart, Checkout
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from models import db, Cart, CartItem, Product, Order, OrderItem, ShippingAddress, PayPalPaymentMethod
from datetime import datetime
from decimal import Decimal
from paypal_service import PayPalService

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/cart')
@login_required
def view_cart():
    """View shopping cart"""
    cart = current_user.cart
    if not cart:
        cart = Cart(user_id=current_user.user_id)
        db.session.add(cart)
        db.session.commit()
    
    cart_items = cart.cart_items.all()
    
    # Calculate totals
    subtotal = sum(item.quantity * item.product.price for item in cart_items)
    
    return render_template('cart.html', 
                         cart_items=cart_items,
                         subtotal=subtotal)


@cart_bp.route('/add-to-cart', methods=['POST'])
@login_required
def add_to_cart():
    """Add product to cart - accepts both form data and JSON"""
    try:
        # Support both form data and JSON
        if request.is_json:
            data = request.get_json()
            product_id = data.get('product_id', type=int)
            quantity = data.get('quantity', 1, type=int)
        else:
            product_id = request.form.get('product_id', type=int)
            quantity = request.form.get('quantity', 1, type=int)
        
        if not product_id or quantity < 1:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        product = Product.query.get(product_id)
        if not product or product.status != 'active':
            return jsonify({'success': False, 'message': 'Product not found or unavailable'}), 404
        
        if product.stock < quantity:
            return jsonify({'success': False, 'message': f'Insufficient stock. Only {product.stock} available.'}), 400
        
        # Get or create cart
        cart = current_user.cart
        if not cart:
            cart = Cart(user_id=current_user.user_id)
            db.session.add(cart)
            db.session.flush()
        
        # Check if product already in cart
        cart_item = CartItem.query.filter_by(
            cart_id=cart.cart_id,
            product_id=product_id
        ).first()
        
        if cart_item:
            # Check if new total quantity exceeds stock
            new_quantity = cart_item.quantity + quantity
            if product.stock < new_quantity:
                return jsonify({'success': False, 'message': f'Cannot add {quantity} more. Only {product.stock - cart_item.quantity} available.'}), 400
            cart_item.quantity = new_quantity
        else:
            cart_item = CartItem(
                cart_id=cart.cart_id,
                product_id=product_id,
                quantity=quantity
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        # Get updated cart count
        cart_count = sum(item.quantity for item in cart.cart_items)
        
        return jsonify({
            'success': True, 
            'message': 'Product added to cart successfully',
            'cart_count': cart_count
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Add to cart error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Failed to add to cart: {str(e)}'}), 500


@cart_bp.route('/update-cart-item', methods=['POST'])
@login_required
def update_cart_item():
    """Update cart item quantity - accepts both form data and JSON"""
    try:
        # Support both form data and JSON
        if request.is_json:
            data = request.get_json()
            cart_item_id = data.get('cart_item_id')
            quantity = data.get('quantity')
        else:
            cart_item_id = request.form.get('cart_item_id', type=int)
            quantity = request.form.get('quantity', type=int)
        
        # Convert to int if not already
        try:
            cart_item_id = int(cart_item_id) if cart_item_id else None
            quantity = int(quantity) if quantity else None
        except (ValueError, TypeError):
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        if not cart_item_id or not quantity or quantity < 1:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        cart_item = CartItem.query.get(cart_item_id)
        if not cart_item:
            return jsonify({'success': False, 'message': 'Cart item not found'}), 404
        
        # Verify cart belongs to current user
        if not cart_item.cart or cart_item.cart.user_id != current_user.user_id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Check product availability
        if cart_item.product.status != 'active':
            return jsonify({'success': False, 'message': 'Product is no longer available'}), 400
        
        if cart_item.product.stock < quantity:
            return jsonify({'success': False, 'message': f'Insufficient stock. Only {cart_item.product.stock} available.'}), 400
        
        cart_item.quantity = quantity
        db.session.commit()
        
        # Refresh cart to get updated totals
        db.session.refresh(cart_item)
        db.session.refresh(cart_item.cart)
        
        # Calculate new totals
        cart = current_user.cart
        if cart:
            subtotal = sum(item.quantity * item.product.price for item in cart.cart_items)
        else:
            subtotal = 0
        
        item_total = cart_item.quantity * cart_item.product.price
        
        return jsonify({
            'success': True,
            'item_total': float(item_total),
            'subtotal': float(subtotal),
            'cart_total': float(subtotal)
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Update cart error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Failed to update cart: {str(e)}'}), 500


@cart_bp.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    """Update cart item quantity - alias for /update-cart-item for backwards compatibility"""
    return update_cart_item()


@cart_bp.route('/remove-cart-item', methods=['POST'])
@cart_bp.route('/cart/remove', methods=['POST'])
@login_required
def remove_cart_item():
    """Remove item from cart - accepts both form data and JSON"""
    try:
        # Support both form data and JSON
        if request.is_json:
            data = request.get_json()
            cart_item_id = data.get('cart_item_id', type=int)
        else:
            cart_item_id = request.form.get('cart_item_id', type=int)
        
        if not cart_item_id:
            return jsonify({'success': False, 'message': 'Invalid request'}), 400
        
        cart_item = CartItem.query.get(cart_item_id)
        if not cart_item or cart_item.cart.user_id != current_user.user_id:
            return jsonify({'success': False, 'message': 'Cart item not found'}), 404
        
        db.session.delete(cart_item)
        db.session.commit()
        
        # Calculate new totals
        cart_items = current_user.cart.cart_items.all()
        subtotal = sum(item.quantity * item.product.price for item in cart_items)
        cart_count = sum(item.quantity for item in cart_items)
        
        return jsonify({
            'success': True,
            'subtotal': float(subtotal),
            'cart_count': cart_count
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Remove cart item error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Failed to remove item: {str(e)}'}), 500


@cart_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout page"""
    # Check if user is authenticated
    if not current_user.is_authenticated:
        flash('Please log in to access checkout', 'error')
        return redirect(url_for('auth.login'))
    
    cart = current_user.cart
    if not cart or not cart.cart_items.count():
        flash('Your cart is empty', 'warning')
        return redirect(url_for('shop.shop'))
    
    # Handle POST: filter cart items by selected IDs
    if request.method == 'POST':
        cart_item_ids_str = request.form.get('cart_item_ids', '')
        if cart_item_ids_str:
            try:
                cart_item_ids = [int(id.strip()) for id in cart_item_ids_str.split(',') if id.strip()]
                cart_items = CartItem.query.filter(
                    CartItem.cart_id == cart.cart_id,
                    CartItem.cart_item_id.in_(cart_item_ids)
                ).all()
            except (ValueError, AttributeError):
                cart_items = cart.cart_items.all()
        else:
            cart_items = cart.cart_items.all()
    else:
        # GET: show all cart items
        cart_items = cart.cart_items.all()
    
    if not cart_items:
        flash('No items selected for checkout', 'warning')
        return redirect(url_for('cart.view_cart'))
    
    from decimal import Decimal
    subtotal = sum(item.quantity * item.product.price for item in cart_items)
    # Convert to float for template display
    subtotal_float = float(subtotal) if isinstance(subtotal, Decimal) else float(subtotal)
    
    # Get user's shipping addresses
    addresses = current_user.shipping_addresses.all()
    default_address = current_user.shipping_addresses.filter_by(is_default=True).first()
    
    return render_template('checkout.html',
                         cart_items=cart_items,
                         subtotal=subtotal_float,
                         addresses=addresses,
                         default_address=default_address)


@cart_bp.route('/process-checkout', methods=['POST'])
@login_required
def process_checkout():
    """Process checkout and create order"""
    try:
        # Check if user is authenticated
        if not current_user.is_authenticated:
            flash('Please log in to complete your order', 'error')
            return redirect(url_for('auth.login'))
        
        cart = current_user.cart
        if not cart or not cart.cart_items.count():
            flash('Your cart is empty', 'warning')
            return redirect(url_for('shop.shop'))
        
        # Get form data
        address_id = request.form.get('shipping_address_id', type=int)
        payment_method = request.form.get('payment_method', 'cash_on_delivery')
        notes = request.form.get('notes', '')
        save_paypal = request.form.get('save_paypal') == 'on'  # Checkbox value
        
        # Get selected cart items (if coming from cart page with selection)
        cart_item_ids_str = request.form.get('cart_item_ids', '')
        if cart_item_ids_str:
            try:
                cart_item_ids = [int(id.strip()) for id in cart_item_ids_str.split(',') if id.strip()]
                cart_items = CartItem.query.filter(
                    CartItem.cart_id == cart.cart_id,
                    CartItem.cart_item_id.in_(cart_item_ids)
                ).all()
            except (ValueError, AttributeError):
                cart_items = cart.cart_items.all()
        else:
            # Use all cart items if no selection specified
            cart_items = cart.cart_items.all()
        
        if not cart_items:
            flash('No items selected for checkout', 'warning')
            return redirect(url_for('cart.checkout'))
        
        if not address_id:
            flash('Please select a shipping address', 'error')
            return redirect(url_for('cart.checkout'))
        
        # Verify address belongs to user
        address = ShippingAddress.query.filter_by(
            address_id=address_id,
            user_id=current_user.user_id
        ).first()
        
        if not address:
            flash('Invalid shipping address', 'error')
            return redirect(url_for('cart.checkout'))
        
        # Calculate total
        from decimal import Decimal
        subtotal = sum(item.quantity * item.product.price for item in cart_items)
        # Convert to Decimal for calculations
        subtotal_decimal = Decimal(str(subtotal)) if not isinstance(subtotal, Decimal) else subtotal
        shipping_fee = Decimal('100.00')
        tax = subtotal_decimal * Decimal('0.12')
        total_amount = float(subtotal_decimal + shipping_fee + tax)
        
        # Check stock availability
        for item in cart_items:
            if item.product.status != 'active':
                flash(f'{item.product.name} is no longer available', 'error')
                return redirect(url_for('cart.checkout'))
            if item.product.stock < item.quantity:
                flash(f'Insufficient stock for {item.product.name}. Only {item.product.stock} available.', 'error')
                return redirect(url_for('cart.checkout'))
        
        # Create order
        # Ensure total_amount is a Decimal for database storage
        if isinstance(total_amount, float):
            total_amount = Decimal(str(total_amount))
        elif not isinstance(total_amount, Decimal):
            total_amount = Decimal(str(total_amount))
        
        order = Order(
            user_id=current_user.user_id,
            status='pending',
            total_amount=total_amount,
            payment_method=payment_method,
            shipping_address_id=address_id
        )
        
        # Add notes if provided and Order model supports it
        if notes and hasattr(Order, 'notes'):
            order.notes = notes
        db.session.add(order)
        db.session.flush()
        
        # Create order items (but don't update stock yet for PayPal)
        for item in cart_items:
            order_item = OrderItem(
                order_id=order.order_id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            )
            db.session.add(order_item)
        
        # Handle payment method
        if payment_method == 'paypal':
            # PayPal payment - create PayPal order
            # Validate PayPal is configured before proceeding
            try:
                # Check if PayPal credentials exist
                if not current_app.config.get('PAYPAL_CLIENT_ID') or not current_app.config.get('PAYPAL_CLIENT_SECRET'):
                    flash('PayPal payment is not available. Please configure PayPal credentials or choose a different payment method.', 'error')
                    return redirect(url_for('cart.checkout'))
                
                paypal_service = PayPalService()
                
                # Prepare order data for PayPal
                items_data = []
                for item in cart_items:
                    items_data.append({
                        'name': item.product.name,
                        'price': float(item.product.price),
                        'quantity': item.quantity,
                        'product': item.product
                    })
                
                # Format shipping address
                address_dict = {
                    'full_name': address.full_name,
                    'address_line1': address.address_line1,
                    'address_line2': address.address_line2 or '',
                    'city': address.city,
                    'province': address.state,  # models use 'state' not 'province'
                    'postal_code': address.postal_code,
                    'country': address.country or 'Philippines'
                }
                
                order_data = {
                    'order_id': order.order_id,
                    'subtotal': float(subtotal),
                    'shipping_fee': float(shipping_fee),
                    'discount_amount': 0.0,
                    'total_amount': float(total_amount),
                    'items': items_data,
                    'shipping_address': address_dict,
                    'save_paypal': save_paypal  # Pass save_paypal flag
                }
                
                # Create PayPal order
                print(f"Creating PayPal order for order_id: {order.order_id}")
                paypal_order = paypal_service.create_order(order_data)
                print(f"PayPal order created: {paypal_order.get('id')}")
                
                # Store PayPal order ID in payment_reference
                order.payment_reference = paypal_order.get('id')
                db.session.commit()
                
                # Find approval URL
                approval_url = None
                links = paypal_order.get('links', [])
                print(f"PayPal order links: {links}")
                for link in links:
                    if link.get('rel') == 'approve':
                        approval_url = link.get('href')
                        break
                
                if approval_url:
                    print(f"Redirecting to PayPal: {approval_url}")
                    # Redirect to PayPal
                    return redirect(approval_url)
                else:
                    raise Exception(f'No approval URL found in PayPal order. Links: {links}')
                    
            except Exception as e:
                db.session.rollback()
                import traceback
                error_trace = traceback.format_exc()
                print(f"PayPal error: {e}")
                print(f"Full traceback: {error_trace}")
                # Provide user-friendly error message
                error_msg = str(e)
                if 'credentials not configured' in error_msg.lower():
                    error_msg = 'PayPal credentials are not configured. Please contact support or use a different payment method.'
                elif 'access token' in error_msg.lower():
                    error_msg = 'Unable to authenticate with PayPal. Please check your PayPal credentials.'
                else:
                    error_msg = f'PayPal payment failed: {error_msg}'
                flash(error_msg, 'error')
                return redirect(url_for('cart.checkout'))
        
        else:
            # Cash on Delivery or other methods - complete order immediately
            # Update product stock
            for item in cart_items:
                item.product.stock -= item.quantity
            
            # Clear cart
            for item in cart_items:
                db.session.delete(item)
            
            db.session.commit()
            
            flash('Order placed successfully!', 'success')
            return redirect(url_for('profile.order_details', order_id=order.order_id))
        
    except Exception as e:
        db.session.rollback()
        print(f"Checkout error: {e}")
        import traceback
        error_trace = traceback.format_exc()
        print(f"Full traceback: {error_trace}")
        
        # Provide more specific error messages
        error_msg = str(e)
        if 'IntegrityError' in error_msg or 'ForeignKeyViolation' in error_msg:
            error_msg = 'Database error. Please contact support.'
        elif 'OperationalError' in error_msg:
            error_msg = 'Database connection error. Please try again.'
        else:
            error_msg = f'Failed to process order: {error_msg}'
        
        flash(error_msg, 'error')
        return redirect(url_for('cart.checkout'))


@cart_bp.route('/paypal/success')
@login_required
def paypal_success():
    """Handle PayPal payment success"""
    try:
        # Get PayPal order details from URL parameters
        paypal_order_id = request.args.get('token')
        payer_id = request.args.get('PayerID')
        
        if not paypal_order_id or not payer_id:
            flash('Missing PayPal payment information', 'error')
            return redirect(url_for('cart.checkout'))
        
        # Find the order by PayPal order ID
        order = Order.query.filter_by(
            payment_reference=paypal_order_id,
            user_id=current_user.user_id
        ).first()
        
        if not order:
            flash('Order not found', 'error')
            return redirect(url_for('profile.my_orders'))
        
        # Capture the PayPal payment
        try:
            paypal_service = PayPalService()
            capture_result = paypal_service.capture_order(paypal_order_id)
            
            if capture_result.get('status') == 'COMPLETED':
                # Update order status
                order.status = 'processing'
                order.payment_status = 'paid'
                
                # Get payment details
                purchase_unit = capture_result.get('purchase_units', [{}])[0]
                payment = purchase_unit.get('payments', {}).get('captures', [{}])[0]
                
                # Store capture ID
                if payment.get('id'):
                    order.payment_reference = payment.get('id')
                
                # Save PayPal payment method if user opted in
                # Check for vault data in the capture result (indicates save_paypal was checked)
                payer_info = capture_result.get('payer', {})
                payment_source = capture_result.get('payment_source', {})
                
                # Check if vault data exists (means user opted to save PayPal)
                if payment_source.get('paypal') and payment_source['paypal'].get('vault'):
                    vault_data = payment_source['paypal']['vault']
                    payment_token = vault_data.get('id')  # Payment method token
                    
                    if payer_info.get('payer_id'):
                        try:
                            # Get payer email if available
                            payer_email = payer_info.get('email_address', '')
                            payer_id = payer_info.get('payer_id')
                            
                            # Check if user already has this PayPal saved
                            existing = PayPalPaymentMethod.query.filter_by(
                                user_id=current_user.user_id,
                                paypal_payer_id=payer_id
                            ).first()
                            
                            if not existing:
                                # Save the PayPal payment method with token
                                saved_paypal = PayPalPaymentMethod(
                                    user_id=current_user.user_id,
                                    paypal_payer_id=payer_id,
                                    paypal_email=payer_email,
                                    payment_token=payment_token,
                                    is_default=not current_user.paypal_payment_methods.filter_by(is_default=True).first()
                                )
                                db.session.add(saved_paypal)
                        except Exception as e:
                            print(f"Error saving PayPal payment method: {e}")
                            # Don't fail the order if saving payment method fails
                
                # Update product stock based on order items
                for order_item in order.order_items:
                    product = Product.query.get(order_item.product_id)
                    if product:
                        product.stock -= order_item.quantity
                
                # Clear cart items that match the order
                if current_user.cart:
                    cart_items = current_user.cart.cart_items.all()
                    order_product_ids = [oi.product_id for oi in order.order_items]
                    for cart_item in cart_items[:]:  # Copy list to avoid modification during iteration
                        if cart_item.product_id in order_product_ids:
                            db.session.delete(cart_item)
                
                db.session.commit()
                
                flash('Payment successful! Your order has been placed.', 'success')
                return redirect(url_for('profile.order_details', order_id=order.order_id))
            else:
                raise Exception('Payment capture failed')
                
        except Exception as e:
            print(f"PayPal capture error: {e}")
            flash(f'Payment capture failed: {str(e)}', 'error')
            return redirect(url_for('cart.checkout'))
            
    except Exception as e:
        db.session.rollback()
        print(f"PayPal success handler error: {e}")
        flash('Failed to process payment. Please try again.', 'error')
        return redirect(url_for('cart.checkout'))


@cart_bp.route('/paypal/cancel')
@login_required
def paypal_cancel():
    """Handle PayPal payment cancellation"""
    paypal_order_id = request.args.get('token')
    
    if paypal_order_id:
        # Find the order by PayPal order ID
        order = Order.query.filter_by(
            payment_reference=paypal_order_id,
            user_id=current_user.user_id
        ).first()
        
        if order:
            # Delete the pending order since payment was cancelled
            try:
                # Delete order items first
                for order_item in order.order_items:
                    db.session.delete(order_item)
                
                # Delete the order
                db.session.delete(order)
                db.session.commit()
                
                flash('Payment was cancelled. Your order has been removed.', 'info')
            except Exception as e:
                db.session.rollback()
                print(f"Error deleting cancelled order: {e}")
    
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/get-cart-count')
def get_cart_count():
    """Get cart item count (AJAX)"""
    if current_user.is_authenticated and current_user.cart:
        count = sum(item.quantity for item in current_user.cart.cart_items)
        return jsonify({'count': count})
    return jsonify({'count': 0})

