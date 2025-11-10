#!/usr/bin/env python3
"""
Add Wishlist Table
Creates the wishlist table in the database
"""

from app import create_app
from models import db

def add_wishlist_table():
    app = create_app()
    
    with app.app_context():
        print("🔧 Adding wishlist table to database...")
        
        # Create wishlist table
        db.create_all()
        
        print("✅ Wishlist table created successfully!")
        print()
        print("You can now use the wishlist feature at:")
        print("   - http://localhost:8000/wishlist")

if __name__ == '__main__':
    add_wishlist_table()

