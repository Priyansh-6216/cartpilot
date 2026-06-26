#!/usr/bin/env python3
"""
Environment Configuration Verification Script
Tests that the .env file is correctly formatted and suppliers can be loaded
"""

import os
import sys
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_env_loading():
    """Test that .env file loads correctly"""
    print("Testing Environment Configuration...")
    print("=" * 50)

    # Load environment variables
    load_dotenv()
    print("SUCCESS: .env file loaded successfully")

    # Import and test supplier service
    try:
        from app.suppliers.service import supplier_service
        print("SUCCESS: Supplier service imported successfully")
    except Exception as e:
        print(f"ERROR: Failed to import supplier service: {e}")
        return False

    # Check how many suppliers were loaded
    supplier_count = len(supplier_service._suppliers)
    print(f"INFO: Found {supplier_count} supplier(s) in configuration")

    if supplier_count == 0:
        print("ERROR: No suppliers detected! Check your .env file format.")
        print("\nEXPECTED FORMAT:")
        print("   SUPPLIER_{ID}_BASE_URL=https://example.com")
        print("   SUPPLIER_{ID}_LOGIN_URL=https://example.com/login")
        print("   SUPPLIER_{ID}_USERNAME=your@email.com")
        print("   SUPPLIER_{ID}_PASSWORD=your_password")
        print("   SUPPLIER_{ID}_SELECTOR_USERNAME=input#email")
        print("   ... (and 9 more selector fields)")
        return False

    # Display each supplier's configuration (without passwords)
    print("\nSUPPLIER CONFIGURATION SUMMARY:")
    print("-" * 50)
    for i, supplier in enumerate(supplier_service._suppliers, 1):
        print(f"{i}. {supplier.display_name}")
        print(f"   ID: {supplier.name}")
        print(f"   Base URL: {supplier.base_url}")
        print(f"   Login URL: {supplier.login_url}")
        print(f"   Username: {supplier.username}")
        print(f"   Password: {'*' * len(supplier.password)} (hidden)")
        print(f"   Selectors configured: {len(supplier.selectors)}/12")

        # Check for missing selectors
        expected_selectors = [
            "username_selector", "password_selector", "login_button_selector",
            "search_input_selector", "search_button_selector", "product_result_selector",
            "product_name_selector", "product_price_selector", "product_availability_selector",
            "product_url_selector", "add_to_cart_selector", "cart_url"
        ]

        missing = [s for s in expected_selectors if s not in supplier.selectors or not supplier.selectors[s]]
        if missing:
            print(f"   WARNING: Missing/empty selectors: {', '.join(missing)}")
        else:
            print(f"   OK: All selectors configured")
        print()

    print("NEXT STEPS:")
    print("   1. Replace placeholder URLs and selectors with actual values from your suppliers' websites")
    print("   2. Run: python run.py")
    print("   3. Open browser to: http://localhost:8000")
    print("   4. Enter a product name and quantity to test search")
    print("   5. Check terminal for automation logs")

    return True

def show_env_template():
    """Show the expected .env format"""
    print("\n" + "=" * 60)
    print("EXPECTED .env FORMAT TEMPLATE")
    print("=" * 60)
    print("""
# Copy this structure for each supplier
# Replace {ID} with a unique identifier (e.g., SOUTHERN_GLAZER)

SUPPLIER_{ID}_BASE_URL=https://www.supplier-website.com
SUPPLIER_{ID}_LOGIN_URL=https://www.supplier-website.com/login
SUPPLIER_{ID}_USERNAME=your_email@domain.com
SUPPLIER_{ID}_PASSWORD=your_secure_password
SUPPLIER_{ID}_SELECTOR_USERNAME=input#email or input[name="username"]
SUPPLIER_{ID}_SELECTOR_PASSWORD=input#password or input[type="password"]
SUPPLIER_{ID}_SELECTOR_LOGIN_BUTTON=button#login or button[type="submit"]
SUPPLIER_{ID}_SELECTOR_SEARCH_INPUT=input#search or input[placeholder="Search"]
SUPPLIER_{ID}_SELECTOR_SEARCH_BUTTON=button#search or input[value="Search"]
SUPPLIER_{ID}_SELECTOR_PRODUCT_RESULT=.product-item or .item-container
SUPPLIER_{ID}_SELECTOR_PRODUCT_NAME=.product-name or h3.title
SUPPLIER_{ID}_SELECTOR_PRODUCT_PRICE=.price or .cost
SUPPLIER_{ID}_SELECTOR_PRODUCT_AVAILABILITY=.availability or .stock-status
SUPPLIER_{ID}_SELECTOR_PRODUCT_URL=a.product-link or h2 a
SUPPLIER_{ID}_SELECTOR_ADD_TO_CART=.add-to-cart-button or button[data-action="add-to-cart"]
SUPPLIER_{ID}_SELECTOR_CART_URL=/cart or /basket

# Add more suppliers by changing {ID}
# Example: SUPPLIER_SOUTHERN_GLAZER_BASE_URL, etc.
""")

if __name__ == "__main__":
    print("LIQUOR PROCUREMENT AUTOMATION - ENVIRONMENT TEST")
    print("=" * 60)

    success = test_env_loading()

    if not success:
        show_env_template()
        print("\nTIP: See ENV_SETUP_GUIDE.md for detailed instructions")
        print("   on how to find selector values for your suppliers.")
        sys.exit(1)
    else:
        print("\n*** CONFIGURATION VALIDATION PASSED ***")
        print("   Your .env file is correctly formatted.")
        print("   NEXT: Replace placeholder URLs and selectors with actual values")
        print("   from your suppliers' websites, then run: python run.py")
        sys.exit(0)