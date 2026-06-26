"""
Database initialization script for the liquor procurement automation system
"""
import asyncio
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from sqlalchemy.orm import sessionmaker
from app.database import engine, Base
from app.database.models import Supplier
import json

def init_database():
    """Initialize the database with tables and sample data"""
    print("Initializing database...")

    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")

    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    try:
        # Check if we already have suppliers
        existing_count = db.query(Supplier).count()
        if existing_count > 0:
            print(f"Database already contains {existing_count} suppliers. Skipping sample data creation.")
            return

        # Sample supplier configurations
        sample_suppliers = [
            {
                "name": "supplier_a",
                "display_name": "Premium Liquor Distributors",
                "base_url": "https://example-distributor-a.com",
                "login_url": "https://example-distributor-a.com/login",
                "enabled": True,
                "config": {
                    "username_selector": "input[name='username']",
                    "password_selector": "input[name='password']",
                    "login_button_selector": "button[type='submit']",
                    "search_input_selector": "input[name='search_query']",
                    "search_button_selector": "button[type='submit']",
                    "product_result_selector": ".product-item",
                    "product_name_selector": ".product-name",
                    "product_price_selector": ".price",
                    "product_availability_selector": ".stock-status",
                    "product_url_selector": "a.product-link",
                    "add_to_cart_selector": ".add-to-cart-button",
                    "cart_url": "/cart"
                }
            },
            {
                "name": "supplier_b",
                "display_name": "Global Beverage Supply",
                "base_url": "https://example-distributor-b.com",
                "login_url": "https://example-distributor-b.com/account/login",
                "enabled": True,
                "config": {
                    "username_selector": "input#email",
                    "password_selector": "input#password",
                    "login_button_selector": "button.login-btn",
                    "search_input_selector": "input#search-input",
                    "search_button_selector": "button.search-btn",
                    "product_result_selector": ".product-card",
                    "product_name_selector": ".product-title",
                    "product_price_selector": ".price-value",
                    "product_availability_selector": ".availability-status",
                    "product_url_selector": "a.product-link",
                    "add_to_cart_selector": ".add-to-cart-btn",
                    "cart_url": "/basket"
                }
            }
        ]

        # Add sample suppliers
        for supplier_data in sample_suppliers:
            supplier_data['config'] = json.dumps(supplier_data['config'])
            supplier = Supplier(**supplier_data)
            db.add(supplier)
            print(f"✓ Added supplier: {supplier_data['display_name']}")

        db.commit()
        print("✓ Sample suppliers added to database")

    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        db.rollback()
        raise
    finally:
        db.close()

    print("Database initialization complete!")

if __name__ == "__main__":
    init_database()