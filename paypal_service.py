"""
PayPal Service Module
Handles PayPal API interactions using PayPal REST API v2
"""
import os
import requests
from flask import current_app


class PayPalService:
    """PayPal service for creating and capturing orders"""
    
    def __init__(self):
        """Initialize PayPal service with credentials from config"""
        self.mode = current_app.config.get('PAYPAL_MODE', 'sandbox')
        self.client_id = current_app.config.get('PAYPAL_CLIENT_ID')
        self.client_secret = current_app.config.get('PAYPAL_CLIENT_SECRET')
        
        # Validate credentials
        if not self.client_id or not self.client_secret:
            raise Exception('PayPal credentials not configured. Please add PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET to your .env file.')
        
        if self.mode == 'live':
            self.base_url = 'https://api.paypal.com'
        else:
            self.base_url = 'https://api.sandbox.paypal.com'
        
        self.access_token = None
    
    def get_access_token(self):
        """Get PayPal OAuth access token"""
        if self.access_token:
            return self.access_token
        
        url = f"{self.base_url}/v1/oauth2/token"
        headers = {
            'Accept': 'application/json',
            'Accept-Language': 'en_US',
        }
        data = {
            'grant_type': 'client_credentials'
        }
        
        response = requests.post(
            url,
            headers=headers,
            data=data,
            auth=(self.client_id, self.client_secret)
        )
        
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            if not self.access_token:
                raise Exception('Failed to get PayPal access token: No token in response')
            return self.access_token
        else:
            error_detail = response.text
            try:
                error_json = response.json()
                error_detail = error_json.get('error_description', error_json.get('error', error_detail))
            except:
                pass
            raise Exception(f'Failed to get PayPal access token (Status {response.status_code}): {error_detail}')
    
    def create_order(self, order_data):
        """Create a PayPal order"""
        access_token = self.get_access_token()
        
        # Get redirect URLs
        base_url = current_app.config.get('PAYPAL_REDIRECT_BASE_URL', 'http://127.0.0.1:5000')
        return_url = f"{base_url}/paypal/success"
        cancel_url = f"{base_url}/paypal/cancel"
        
        # Calculate totals
        subtotal = order_data.get('subtotal', 0)
        shipping_fee = order_data.get('shipping_fee', 100.00)
        discount_amount = order_data.get('discount_amount', 0)
        total_amount = order_data.get('total_amount', subtotal + shipping_fee)
        
        # Format items for PayPal
        items = self.format_items(order_data.get('items', []))
        
        # Format shipping address
        shipping_address = self.format_shipping_address(order_data.get('shipping_address'))
        
        # Build order payload
        order_payload = {
            'intent': 'CAPTURE',
            'purchase_units': [
                {
                    'reference_id': str(order_data.get('order_id')),
                    'amount': {
                        'currency_code': 'PHP',
                        'value': f"{total_amount:.2f}",
                        'breakdown': {
                            'item_total': {
                                'currency_code': 'PHP',
                                'value': f"{subtotal:.2f}"
                            },
                            'shipping': {
                                'currency_code': 'PHP',
                                'value': f"{shipping_fee:.2f}"
                            },
                            'discount': {
                                'currency_code': 'PHP',
                                'value': f"{discount_amount:.2f}"
                            }
                        }
                    },
                    'description': f"FitFuel Order #{order_data.get('order_id')}",
                    'items': items,
                    'shipping': shipping_address
                }
            ],
            'application_context': {
                'return_url': return_url,
                'cancel_url': cancel_url,
                'brand_name': 'FitFuel',
                'landing_page': 'BILLING',
                'shipping_preference': 'SET_PROVIDED_ADDRESS',
                'user_action': 'PAY_NOW'
            }
        }
        
        # Add payment method token if saving for later
        if order_data.get('save_paypal', False):
            order_payload['payment_source'] = {
                'paypal': {
                    'vault': {
                        'store_in_vault': 'ON_SUCCESS',
                        'description': 'Save PayPal for future purchases',
                        'usage_pattern': 'MERCHANT'
                    }
                }
            }
        
        
        url = f"{self.base_url}/v2/checkout/orders"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}',
            'PayPal-Request-Id': str(order_data.get('order_id', ''))
        }
        
        response = requests.post(url, json=order_payload, headers=headers)
        
        if response.status_code == 201:
            return response.json()
        else:
            error_detail = response.text
            try:
                error_json = response.json()
                error_detail = error_json.get('message', error_json.get('error_description', error_detail))
            except:
                pass
            raise Exception(f'Failed to create PayPal order (Status {response.status_code}): {error_detail}')
    
    def capture_order(self, order_id):
        """Capture a PayPal order"""
        access_token = self.get_access_token()
        
        url = f"{self.base_url}/v2/checkout/orders/{order_id}/capture"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}',
            'PayPal-Request-Id': str(order_id)
        }
        
        response = requests.post(url, headers=headers)
        
        if response.status_code == 201:
            return response.json()
        else:
            error_detail = response.text
            try:
                error_json = response.json()
                error_detail = error_json.get('message', error_json.get('error_description', error_detail))
            except:
                pass
            raise Exception(f'Failed to capture PayPal order (Status {response.status_code}): {error_detail}')
    
    def format_items(self, items):
        """Format order items for PayPal API"""
        formatted_items = []
        
        for item in items:
            # Handle both dict and object formats
            if isinstance(item, dict):
                name = item.get('name', item.get('product', {}).get('name', 'Product'))
                price = float(item.get('price', item.get('product', {}).get('price', 0)))
                quantity = int(item.get('quantity', 1))
            else:
                # Assume it's an object with attributes
                name = getattr(item.product, 'name', 'Product') if hasattr(item, 'product') else 'Product'
                price = float(getattr(item.product, 'price', 0) if hasattr(item, 'product') else getattr(item, 'price', 0))
                quantity = int(getattr(item, 'quantity', 1))
            
            formatted_items.append({
                'name': name,
                'unit_amount': {
                    'currency_code': 'PHP',
                    'value': f"{price:.2f}"
                },
                'quantity': str(quantity),
                'category': 'PHYSICAL_GOODS'
            })
        
        return formatted_items
    
    def format_shipping_address(self, address):
        """Format shipping address for PayPal API"""
        if not address:
            return {}
        
        # Handle both dict and object formats
        if isinstance(address, dict):
            return {
                'name': {
                    'full_name': address.get('full_name', '')
                },
                'address_line_1': address.get('address_line1', address.get('address', '')),
                'address_line_2': address.get('address_line2', ''),
                'admin_area_2': address.get('city', ''),
                'admin_area_1': address.get('province', address.get('state', '')),
                'postal_code': address.get('postal_code', ''),
                'country_code': address.get('country', 'PH').upper()[:2] if address.get('country') else 'PH'
            }
        else:
            # Assume it's an object with attributes
            return {
                'name': {
                    'full_name': getattr(address, 'full_name', '')
                },
                'address_line_1': getattr(address, 'address_line1', getattr(address, 'address', '')),
                'address_line_2': getattr(address, 'address_line2', ''),
                'admin_area_2': getattr(address, 'city', ''),
                'admin_area_1': getattr(address, 'province', getattr(address, 'state', '')),
                'postal_code': getattr(address, 'postal_code', ''),
                'country_code': getattr(address, 'country', 'PH').upper()[:2] if hasattr(address, 'country') and address.country else 'PH'
            }

