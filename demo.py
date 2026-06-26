#!/usr/bin/env python3
"""
Demo script for the Liquor Procurement Automation System
Shows the core functionality without requiring actual supplier websites
"""

import asyncio
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.product_matcher import ProductMatcher
from app.suppliers.base_adapter import SupplierConfig

def demo_product_matching():
    """Demonstrate the product matching capabilities"""
    print("=" * 60)
    print("LIQUOR PROCUREMENT AUTOMATION SYSTEM - DEMO")
    print("=" * 60)
    print("\n1. PRODUCT MATCHING DEMONSTRATION")
    print("-" * 40)

    # Test cases showing various matching scenarios
    test_cases = [
        ("Tito's Vodka 750ml", "Titos Vodka 750ML"),
        ("Grey Goose Vodka 1L", "Grey Goose Vodka 1.0 L"),
        ("Jack Daniel's Tennessee Whiskey", "Jack Daniel's Old No. 7"),
        ("Patron Silver Tequila", "Patron Silver Tequila 750ml"),
        ("Bombay Sapphire Gin", "Bombay Sapphire London Dry Gin"),
        ("Maker's Mark Bourbon", "Maker's Mark Bourbon Whisky"),
    ]

    for query, candidate in test_cases:
        score = ProductMatcher.calculate_match_score(query, candidate)
        brand1, size1 = ProductMatcher.extract_brand_and_size(query)
        brand2, size2 = ProductMatcher.extract_brand_and_size(candidate)

        print(f"\nQuery:      '{query}'")
        print(f"Candidate:  '{candidate}'")
        print(f"Match:      {score}%")
        print(f"Brand 1:    {brand1} ({size1})")
        print(f"Brand 2:    {brand2} ({size2})")

        # Text-based indicator instead of emojis
        if score >= 80:
            print(f"Match:      EXCELLENT")
        elif score >= 60:
            print(f"Match:      GOOD")
        elif score >= 40:
            print(f"Match:      FAIR")
        else:
            print(f"Match:      POOR")

    print("\n" + "=" * 60)
    print("2. SUPPLIER CONFIGURATION EXAMPLE")
    print("-" * 40)

    # Example supplier configuration
    example_config = SupplierConfig(
        name="example_supplier",
        display_name="Premium Liquor Distributors Inc.",
        base_url="https://www.premiumliquor.example.com",
        login_url="https://www.premiumliquor.example.com/account/login",
        username_selector="input#email-address",
        password_selector="input#password-field",
        login_button_selector="button#login-btn",
        search_input_selector="input#search-products",
        search_button_selector="button#search-submit",
        product_result_selector=".product-listing",
        product_name_selector=".product-title",
        product_price_selector=".price-value",
        product_availability_selector=".stock-status",
        product_url_selector="a.product-link",
        add_to_cart_selector=".add-to-cart-button",
        cart_url="/shopping-cart"
    )

    print(f"Supplier:   {example_config.display_name}")
    print(f"Base URL:   {example_config.base_url}")
    print(f"Login URL:  {example_config.login_url}")
    print(f"Username Selector: {example_config.username_selector}")
    print(f"Password Selector: {example_config.password_selector}")

    print("\n" + "=" * 60)
    print("3. SYSTEM ARCHITECTURE OVERVIEW")
    print("-" * 40)
    print("""
    [Web Interface] -> [API Layer] -> [Product Matching]
                           -> [Supplier Service] -> [Supplier Adapters]
                                                             -> [Database]
    """)

    print("=" * 60)
    print("4. KEY FEATURES")
    print("-" * 40)
    features = [
        "Automated login & session management",
        "Intelligent product matching with confidence scores",
        "Brand and size extraction for accurate matching",
        "Multi-supplier search and comparison",
        "Secure credential management via environment variables",
        "Extensible architecture for adding new suppliers",
        "Responsive web interface with real-time feedback",
        "Comprehensive error handling and logging",
        "Docker-ready for easy deployment",
        "Automatic API documentation (Swagger UI)"
    ]

    for feature in features:
        print(f"  * {feature}")

    print("\n" + "=" * 60)
    print("5. GETTING STARTED")
    print("-" * 40)
    print("""
    To run the full system:

    1. Install dependencies:
       pip install -r requirements.txt
       playwright install chromium

    2. Configure environment:
       cp .env.example .env
       # Edit .env with your database and supplier credentials

    3. Initialize database:
       python init_db.py

    4. Start the application:
       python run.py
       # OR using Docker
       docker-compose up --build

    5. Open your browser to:
       http://localhost:8000

    6. For API documentation:
       http://localhost:8000/docs
    """)

    print("=" * 60)
    print("Demo completed! The system is ready to automate your liquor orders.")
    print("=" * 60)

if __name__ == "__main__":
    demo_product_matching()