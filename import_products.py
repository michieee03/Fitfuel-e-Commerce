#!/usr/bin/env python3
"""
Import FitFuel Products
This script imports all products from the FitFuel catalog into the database
"""

from app import create_app
from models import db, Product, Category, Subcategory
import json

def import_products():
    app = create_app()
    
    with app.app_context():
        # Product catalog data
        products_data = [
            # Gym Accessories - Lifting Gear
            {"name": "Chalk Ball", "category": "Gym Accessories", "subcategory": "Lifting Gear", "price": 200, "stock": 75, "description": "Enhance grip and reduce sweat with high-quality gym chalk. Perfect for lifting, climbing, and CrossFit."},
            {"name": "Barbell Pads", "category": "Gym Accessories", "subcategory": "Lifting Gear", "price": 750, "stock": 50, "description": "Protect your joints during intense workouts with durable, cushioned pads ideal for knees, elbows, and floors."},
            {"name": "Weightlifting Belt", "category": "Gym Accessories", "subcategory": "Lifting Gear", "price": 850, "stock": 50, "description": "Maximize support during heavy lifts. This belt helps stabilize your core and lower back for better performance and safety."},
            {"name": "Weightlifting Gloves", "category": "Gym Accessories", "subcategory": "Lifting Gear", "price": 1390, "stock": 75, "description": "Prevent calluses and improve grip with padded gloves designed for comfort and durability."},
            {"name": "Wrist Straps (For Weightlifting)", "category": "Gym Accessories", "subcategory": "Lifting Gear", "price": 595, "stock": 75, "description": "Boost your lifting power by reducing grip fatigue which is perfect for deadlifts, rows, and heavy pulls."},
            
            # Gym Accessories - Recovery Tools
            {"name": "Resistance Band", "category": "Gym Accessories", "subcategory": "Recovery Tools", "price": 990, "stock": 100, "description": "Versatile resistance bands for strength training, stretching, or rehabilitation workouts at home or in the gym."},
            {"name": "Compression Sleeves (Arm)", "category": "Gym Accessories", "subcategory": "Recovery Tools", "price": 290, "stock": 100, "description": "Improve blood flow and reduce muscle fatigue with breathable, supportive compression sleeves."},
            {"name": "Gel Pack (Hot and Cold)", "category": "Gym Accessories", "subcategory": "Recovery Tools", "price": 395, "stock": 100, "description": "Gel packs for targeted relief, soothe sore muscles, reduce inflammation, and speed up recovery."},
            {"name": "Massage Gun", "category": "Gym Accessories", "subcategory": "Recovery Tools", "price": 1190, "stock": 100, "description": "Deep tissue massage gun designed to relieve soreness, improve circulation, and promote faster muscle recovery."},
            {"name": "Stretching Strap (Multiloop)", "category": "Gym Accessories", "subcategory": "Recovery Tools", "price": 850, "stock": 100, "description": "Improve flexibility and mobility with a multi-loop stretching strap, great for yoga, PT, or cool-downs."},
            
            # Gym Accessories - Hydration & Storage
            {"name": "Cooling Towel (Instant Cooling)", "category": "Gym Accessories", "subcategory": "Hydration & Storage", "price": 250, "stock": 50, "description": "Stay cool during workouts with a reusable cooling towel. Just wet, wring, and snap to activate."},
            {"name": "Dufflebag", "category": "Gym Accessories", "subcategory": "Hydration & Storage", "price": 2000, "stock": 30, "description": "Spacious and durable dufflebag with multiple compartments to store your gear, clothes, and shoes in style."},
            {"name": "Electrolyte Tablets", "category": "Gym Accessories", "subcategory": "Hydration & Storage", "price": 220, "stock": 300, "description": "Replenish lost electrolytes and stay hydrated during intense workouts. Easy to dissolve and refreshing."},
            {"name": "Meal Prep Box", "category": "Gym Accessories", "subcategory": "Hydration & Storage", "price": 390, "stock": 50, "description": "BPA-free and microwave-safe containers to organize your meals and hit your nutrition goals on the go."},
            {"name": "Shaker Bottle", "category": "Gym Accessories", "subcategory": "Hydration & Storage", "price": 195, "stock": 100, "description": "Leak-proof shaker bottle with a mixing ball for smooth protein shakes and supplement drinks anytime."},
            
            # Gym Equipment - Weights
            {"name": "Olympic Bar", "category": "Gym Equipment", "subcategory": "Weights", "price": 5550, "stock": 10, "description": "Heavy-duty barbell built for Olympic lifts, powerlifting, and general strength training."},
            {"name": "Dumbbell Set", "category": "Gym Equipment", "subcategory": "Weights", "price": 14995, "stock": 20, "description": "High-quality dumbbells for home or gym use which is ideal for strength, toning, and full-body workouts."},
            {"name": "Kettlebell", "category": "Gym Equipment", "subcategory": "Weights", "price": 1750, "stock": 20, "description": "Versatile and durable kettlebell designed for dynamic strength training, conditioning, and cardio."},
            {"name": "Medicine Ball (2kg)", "category": "Gym Equipment", "subcategory": "Weights", "price": 2195, "stock": 30, "description": "Improve core strength, coordination, and explosive power with a rubber-grip medicine ball."},
            {"name": "Weight Plates (10lbs)", "category": "Gym Equipment", "subcategory": "Weights", "price": 3490, "stock": 30, "description": "Olympic-sized weight plates made of rubber or steel for safe, balanced, and effective lifting."},
            
            # Gym Equipment - Calisthenic Equipment
            {"name": "Dip Belts", "category": "Gym Equipment", "subcategory": "Calisthenic Equipment", "price": 1990, "stock": 40, "description": "Add extra weight to dips or pull-ups with a durable chain dip belt for strength progression."},
            {"name": "Gymnastic Ring", "category": "Gym Equipment", "subcategory": "Calisthenic Equipment", "price": 2990, "stock": 30, "description": "Portable and adjustable rings perfect for bodyweight training, strength, and stability exercises."},
            {"name": "Jump Rope", "category": "Gym Equipment", "subcategory": "Calisthenic Equipment", "price": 490, "stock": 30, "description": "Lightweight, fast-spinning jump rope designed for cardio, endurance, and coordination training."},
            {"name": "Lockable Pull-up Bar", "category": "Gym Equipment", "subcategory": "Calisthenic Equipment", "price": 2190, "stock": 20, "description": "Sturdy door-mounted pull-up bar with secure locking mechanism for safe upper body workouts."},
            {"name": "Parallette", "category": "Gym Equipment", "subcategory": "Calisthenic Equipment", "price": 3495, "stock": 20, "description": "Heavy-duty parallettes for advanced calisthenics, handstands, L-sits, and bodyweight training."},
            
            # Gym Equipment - Mobility Tools
            {"name": "Foam Roller", "category": "Gym Equipment", "subcategory": "Mobility Tools", "price": 795, "stock": 30, "description": "Relieve muscle tension and improve recovery with a high-density foam roller."},
            {"name": "Massage Stick (Flexible)", "category": "Gym Equipment", "subcategory": "Mobility Tools", "price": 200, "stock": 50, "description": "Portable massage stick to roll out tight muscles, improve blood flow, and ease soreness on the go."},
            {"name": "Mobility Ball", "category": "Gym Equipment", "subcategory": "Mobility Tools", "price": 250, "stock": 50, "description": "Target knots and trigger points with a compact mobility ball which is perfect for deep tissue release."},
            {"name": "Yoga Strap", "category": "Gym Equipment", "subcategory": "Mobility Tools", "price": 400, "stock": 40, "description": "Improve flexibility and reach deeper stretches with this soft yet durable yoga strap."},
            {"name": "Yoga Mat", "category": "Gym Equipment", "subcategory": "Mobility Tools", "price": 1995, "stock": 30, "description": "Non-slip, cushioned yoga mat for balance, support, and comfort during stretching, yoga, or floor exercises."},
            
            # Gym Supplements - Protein Powders
            {"name": "Muscle Tech Whey Protein", "category": "Gym Supplements", "subcategory": "Protein Powders", "price": 2499, "stock": 30, "description": "High-quality whey blend packed with essential amino acids to support muscle recovery and growth."},
            {"name": "Nitro Tech Whey Protein", "category": "Gym Supplements", "subcategory": "Protein Powders", "price": 2799, "stock": 20, "description": "Advanced formula with creatine and whey isolate, designed for lean muscle building and strength gains."},
            {"name": "Gold Standard Whey Protein", "category": "Gym Supplements", "subcategory": "Protein Powders", "price": 2999, "stock": 30, "description": "The gold standard of protein, 100% whey blend with BCAAs for fast absorption and lean muscle support."},
            {"name": "Rule 1 R1 Whey Blend", "category": "Gym Supplements", "subcategory": "Protein Powders", "price": 2699, "stock": 40, "description": "Clean and fast-digesting protein blend with zero fillers, ideal for muscle maintenance and recovery."},
            {"name": "Dymatize Elite 100% Whey Protein", "category": "Gym Supplements", "subcategory": "Protein Powders", "price": 2599, "stock": 40, "description": "Elite-quality whey designed for high-performance athletes, rich in protein and low in sugar and fat."},
            
            # Gym Supplements - Pre-workout Boosters
            {"name": "VAPORX5 Muscle Tech", "category": "Gym Supplements", "subcategory": "Pre-workout Boosters", "price": 1599, "stock": 30, "description": "All-in-one pre-workout delivering explosive energy, enhanced focus, and superior muscle pumps."},
            {"name": "Cellucor C4", "category": "Gym Supplements", "subcategory": "Pre-workout Boosters", "price": 1499, "stock": 30, "description": "Popular pre-workout with just the right kick, contains beta-alanine, creatine, and caffeine for energy and endurance."},
            {"name": "Nutrex Outrage Ultra-Stim Pre-Workout", "category": "Gym Supplements", "subcategory": "Pre-workout Boosters", "price": 1799, "stock": 50, "description": "Ultra-intense stimulant pre-workout designed to push your performance and alertness to the limit."},
            {"name": "Prosupps Dr. Jekyll Pre-Workout", "category": "Gym Supplements", "subcategory": "Pre-workout Boosters", "price": 1699, "stock": 50, "description": "Low-stim formula with a focus on strength, pump, and performance which is ideal for late-night sessions."},
            {"name": "GAT Nitraflex Extreme Sport", "category": "Gym Supplements", "subcategory": "Pre-workout Boosters", "price": 1899, "stock": 40, "description": "Hardcore energy and testosterone-boosting pre-workout to power through your toughest training days."},
            
            # Gym Supplements - Vitamins
            {"name": "Pharex Vitamin B-Complex", "category": "Gym Supplements", "subcategory": "Vitamins", "price": 250, "stock": 60, "description": "Daily dose of essential B vitamins to support nerve health, energy production, and muscle function."},
            {"name": "Enervon Vitamin C Effervescent", "category": "Gym Supplements", "subcategory": "Vitamins", "price": 299, "stock": 60, "description": "Boost immunity and energy with a tangy, fast-absorbing effervescent Vitamin C + B-complex drink."},
            {"name": "Ceelin Vitamin C Chewable (20 tabs)", "category": "Gym Supplements", "subcategory": "Vitamins", "price": 180, "stock": 60, "description": "Tasty and effective Vitamin C supplement to support immune defense which is ideal for kids and adults."},
            {"name": "Maxvit Softgel (20 capsules)", "category": "Gym Supplements", "subcategory": "Vitamins", "price": 350, "stock": 60, "description": "Complete multivitamin with royal jelly and ginseng to enhance stamina, immunity, and overall wellness."},
            {"name": "Revicon Forte (30 tabs)", "category": "Gym Supplements", "subcategory": "Vitamins", "price": 420, "stock": 60, "description": "Fortified with amino acids, B-vitamins, and minerals to support recovery, strength, and daily performance."},
        ]
        
        print("🚀 Starting product import...")
        print(f"📦 Total products to import: {len(products_data)}")
        print()
        
        # Get or create categories and subcategories
        category_map = {}
        subcategory_map = {}
        
        for product_data in products_data:
            cat_name = product_data['category']
            subcat_name = product_data.get('subcategory')
            
            # Get or create category
            if cat_name not in category_map:
                category = Category.query.filter_by(name=cat_name).first()
                if not category:
                    category = Category(name=cat_name, description=f"{cat_name} products")
                    db.session.add(category)
                    db.session.flush()
                    print(f"✅ Created category: {cat_name}")
                category_map[cat_name] = category
            
            # Get or create subcategory
            if subcat_name and subcat_name not in subcategory_map:
                category = category_map[cat_name]
                subcategory = Subcategory.query.filter_by(
                    name=subcat_name,
                    category_id=category.category_id
                ).first()
                if not subcategory:
                    subcategory = Subcategory(
                        name=subcat_name,
                        category_id=category.category_id,
                        description=f"{subcat_name} items"
                    )
                    db.session.add(subcategory)
                    db.session.flush()
                    print(f"✅ Created subcategory: {subcat_name}")
                subcategory_map[subcat_name] = subcategory
        
        db.session.commit()
        print()
        print("=" * 60)
        print("📝 Importing products...")
        print("=" * 60)
        
        # Add products
        added_count = 0
        skipped_count = 0
        
        for product_data in products_data:
            # Check if product already exists
            existing = Product.query.filter_by(name=product_data['name']).first()
            if existing:
                print(f"⏭️  Skipped (exists): {product_data['name']}")
                skipped_count += 1
                continue
            
            category = category_map[product_data['category']]
            subcategory = subcategory_map.get(product_data.get('subcategory'))
            
            product = Product(
                name=product_data['name'],
                description=product_data['description'],
                price=product_data['price'],
                category_id=category.category_id,
                subcategory_id=subcategory.subcategory_id if subcategory else None,
                stock=product_data['stock'],
                images=json.dumps([]),  # Empty images for now
                status='active'
            )
            
            db.session.add(product)
            added_count += 1
            print(f"✅ Added: {product_data['name']} - ₱{product_data['price']} (Stock: {product_data['stock']})")
        
        db.session.commit()
        
        print()
        print("=" * 60)
        print("🎉 Import Complete!")
        print("=" * 60)
        print(f"✅ Products added: {added_count}")
        print(f"⏭️  Products skipped: {skipped_count}")
        print(f"📊 Total products in database: {Product.query.count()}")
        print()
        print("🌐 Access your products at:")
        print("   - Shop: http://localhost:8000/shop")
        print("   - Admin: http://localhost:8000/admin/products")

if __name__ == '__main__':
    import_products()

