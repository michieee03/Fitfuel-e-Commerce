"""
Database Initialization Script for FitFuel
This script creates all database tables and optionally seeds initial data
"""
from app import create_app
from models import db, User, Category, Subcategory, Product, Setting
import json

def init_database():
    """Initialize database with tables and seed data"""
    app = create_app()
    
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("✓ Database tables created successfully!")
        
        # Check if we need to seed data
        if User.query.count() == 0:
            print("\nSeeding initial data...")
            seed_data()
            print("✓ Initial data seeded successfully!")
        else:
            print("\n⚠ Database already contains data. Skipping seed data.")
        
        print("\n✓ Database initialization complete!")


def seed_data():
    """Seed initial data"""
    try:
        # Create admin user
        admin = User(
            username='admin',
            email='admin@fitfuel.com',
            role='admin',
            status='active'
        )
        admin.set_password('admin123')  # Change this in production!
        db.session.add(admin)
        
        # Create test customer
        customer = User(
            username='customer',
            email='customer@fitfuel.com',
            role='customer',
            status='active'
        )
        customer.set_password('customer123')
        db.session.add(customer)
        
        print("  ✓ Created admin and customer users")
        
        # Create categories
        categories_data = [
            {'name': 'Gym Accessories', 'description': 'Essential gym accessories for your workout'},
            {'name': 'Gym Equipment', 'description': 'Professional grade gym equipment'},
            {'name': 'Gym Supplements', 'description': 'Premium nutrition and supplements'},
        ]
        
        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            db.session.add(category)
            categories.append(category)
        
        db.session.flush()  # Get category IDs
        print("  ✓ Created categories")
        
        # Create subcategories
        subcategories_data = [
            {'category_id': categories[0].category_id, 'name': 'Gym Bags', 'description': 'Durable gym bags'},
            {'category_id': categories[0].category_id, 'name': 'Water Bottles', 'description': 'Hydration essentials'},
            {'category_id': categories[0].category_id, 'name': 'Gloves & Wraps', 'description': 'Hand protection'},
            {'category_id': categories[1].category_id, 'name': 'Weights', 'description': 'Dumbbells and barbells'},
            {'category_id': categories[1].category_id, 'name': 'Resistance Bands', 'description': 'Versatile training bands'},
            {'category_id': categories[2].category_id, 'name': 'Protein Powder', 'description': 'Build muscle mass'},
            {'category_id': categories[2].category_id, 'name': 'Pre-Workout', 'description': 'Energy boosters'},
        ]
        
        for sub_data in subcategories_data:
            subcategory = Subcategory(**sub_data)
            db.session.add(subcategory)
        
        print("  ✓ Created subcategories")
        
        # Create sample products
        sample_products = [
            {
                'name': 'Premium Gym Bag',
                'description': 'Spacious and durable gym bag with multiple compartments',
                'price': 49.99,
                'category_id': categories[0].category_id,
                'stock': 50,
                'status': 'active',
                'is_popular': True,
                'images': json.dumps(['uploads/products/gym-bag.jpg'])
            },
            {
                'name': 'Whey Protein Isolate',
                'description': 'Pure whey protein for muscle building and recovery',
                'price': 59.99,
                'category_id': categories[2].category_id,
                'stock': 100,
                'status': 'active',
                'is_best_seller': True,
                'images': json.dumps(['uploads/products/protein.jpg'])
            },
            {
                'name': 'Adjustable Dumbbells Set',
                'description': 'Professional grade adjustable dumbbells 5-50 lbs',
                'price': 299.99,
                'category_id': categories[1].category_id,
                'stock': 25,
                'status': 'active',
                'is_best_seller': True,
                'images': json.dumps(['uploads/products/dumbbells.jpg'])
            },
        ]
        
        for prod_data in sample_products:
            product = Product(**prod_data)
            db.session.add(product)
        
        print("  ✓ Created sample products")
        
        # Create settings
        settings = [
            Setting(key_name='site_name', value='FitFuel'),
            Setting(key_name='site_email', value='info@fitfuel.com'),
            Setting(key_name='currency', value='PHP'),
            Setting(key_name='shipping_fee', value='50'),
            Setting(key_name='free_shipping_threshold', value='2000'),
        ]
        
        for setting in settings:
            db.session.add(setting)
        
        print("  ✓ Created settings")
        
        db.session.commit()
        
        print("\n  Default Credentials:")
        print("  Admin - username: admin, password: admin123")
        print("  Customer - username: customer, password: customer123")
        print("  ⚠ IMPORTANT: Change these passwords in production!")
        
    except Exception as e:
        db.session.rollback()
        print(f"\n✗ Error seeding data: {e}")
        raise


if __name__ == '__main__':
    init_database()

