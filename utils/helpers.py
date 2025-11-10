"""
Helper utility functions
"""
import os
from werkzeug.utils import secure_filename
from flask import current_app
from datetime import datetime


def allowed_file(filename, allowed_extensions=None):
    """Check if file extension is allowed"""
    if allowed_extensions is None:
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})
    
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def save_upload_file(file, upload_type='products'):
    """
    Save uploaded file and return relative path
    
    Args:
        file: FileStorage object
        upload_type: 'products', 'profile', or 'content'
    
    Returns:
        str: Relative path to saved file or None
    """
    if not file or not file.filename:
        return None
    
    if not allowed_file(file.filename):
        return None
    
    filename = secure_filename(file.filename)
    timestamp = int(datetime.now().timestamp())
    name_part, ext = os.path.splitext(filename)
    
    # Create unique filename
    unique_filename = f"{upload_type}_{timestamp}_{name_part[:20]}{ext}"
    
    # Create upload directory if it doesn't exist
    upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], upload_type)
    os.makedirs(upload_folder, exist_ok=True)
    
    # Save file
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)
    
    # Return relative path
    return f'uploads/{upload_type}/{unique_filename}'


def format_currency(amount, currency='PHP'):
    """Format amount as currency"""
    if currency == 'PHP':
        return f'₱{amount:,.2f}'
    elif currency == 'USD':
        return f'${amount:,.2f}'
    else:
        return f'{currency} {amount:,.2f}'


def get_image_url(images_json):
    """
    Get first image URL from JSON images field
    
    Args:
        images_json: JSON string or list of image paths
    
    Returns:
        str: First image path or placeholder
    """
    import json
    
    if not images_json:
        return 'img/placeholder.svg'
    
    if isinstance(images_json, str):
        try:
            images = json.loads(images_json)
        except:
            return images_json
    else:
        images = images_json
    
    if isinstance(images, list) and images:
        return images[0]
    
    return 'img/placeholder.svg'


def paginate_query(query, page=1, per_page=20):
    """
    Paginate SQLAlchemy query
    
    Args:
        query: SQLAlchemy query object
        page: Current page number
        per_page: Items per page
    
    Returns:
        dict: Pagination data
    """
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        'items': pagination.items,
        'page': page,
        'per_page': per_page,
        'total': pagination.total,
        'pages': pagination.pages,
        'has_prev': pagination.has_prev,
        'has_next': pagination.has_next,
        'prev_num': pagination.prev_num,
        'next_num': pagination.next_num
    }

