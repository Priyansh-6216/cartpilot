# ===========================================
# DATABASE CONFIGURATION
# ===========================================
DATABASE_URL=postgresql://user:password@localhost/liquor_procurement

# ===========================================
# SUPPLIER CONFIGURATION 
# ===========================================
# Format for each supplier: 
#   SUPPLIER_{UNIQUE_ID}_PROPERTY=value
# Replace {UNIQUE_ID} with a name for your supplier (no spaces, use underscores)
# Example: SOUTHERN_GLAZER, REPUBLIC_NATIONAL, total_wine, etc.

# ----- FIRST SUPPLIER (REPLACE THESE VALUES WITH YOURS) -----
# Supplier ID: Use a short identifier (e.g., SOUTHERN_GLAZER)
SUPPLIER_FIRST_SUPPLIER_BASE_URL=https://www.example-supplier1.com
SUPPLIER_FIRST_SUPPLIER_LOGIN_URL=https://www.example-supplier1.com/login
SUPPLIER_FIRST_SUPPLIER_USERNAME=your_email@supplier1.com
SUPPLIER_FIRST_SUPPLIER_PASSWORD=your_password_for_supplier1
# CSS SELECTORS (CRITICAL FOR AUTOMATION - GET THESE FROM BROWSER)
SUPPLIER_FIRST_SUPPLIER_SELECTOR_USERNAME=input#email or input[name="username"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PASSWORD=input#password or input[type="password"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_LOGIN_BUTTON=button#login or button[type="submit"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_SEARCH_INPUT=input#search or input[placeholder="Search"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_SEARCH_BUTTON=button#search or input[value="Search"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PRODUCT_RESULT=.product-item or .item-container
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PRODUCT_NAME=.product-name or h3.title
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PRODUCT_PRICE=.price or .cost
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PRODUCT_AVAILABILITY=.availability or .stock-status
SUPPLIER_FIRST_SUPPLIER_SELECTOR_PRODUCT_URL=a.product-link or h2 a
SUPPLIER_FIRST_SUPPLIER_SELECTOR_ADD_TO_CART=.add-to-cart-button or button[data-action="add-to-cart"]
SUPPLIER_FIRST_SUPPLIER_SELECTOR_CART_URL=/cart or /basket

# ----- SECOND SUPPLIER (REPLACE THESE VALUES WITH YOURS) -----
# Supplier ID: Use a different short identifier (e.g., REPUBLIC_NATIONAL)
SUPPLIER_SECOND_SUPPLIER_BASE_URL=https://www.example-supplier2.com
SUPPLIER_SECOND_SUPPLIER_LOGIN_URL=https://www.example-supplier2.com/account/signin
SUPPLIER_SECOND_SUPPLIER_USERNAME=your_email@supplier2.com
SUPPLIER_SECOND_SUPPLIER_PASSWORD=your_password_for_supplier2
# CSS SELECTORS (CRITICAL FOR AUTOMATION - GET THESE FROM BROWSER)
SUPPLIER_SECOND_SUPPLIER_SELECTOR_USERNAME=input#user-id
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PASSWORD=input#password
SUPPLIER_SECOND_SUPPLIER_SELECTOR_LOGIN_BUTTON=button.sign-in-btn
SUPPLIER_SECOND_SUPPLIER_SELECTOR_SEARCH_INPUT=input.search-box
SUPPLIER_SECOND_SUPPLIER_SELECTOR_SEARCH_BUTTON=button.search-btn
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PRODUCT_RESULT=.product-listing
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PRODUCT_NAME=.product-title
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PRODUCT_PRICE=.price-value
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PRODUCT_AVAILABILITY=.stock-status
SUPPLIER_SECOND_SUPPLIER_SELECTOR_PRODUCT_URL=a.product-link
SUPPLIER_SECOND_SUPPLIER_SELECTOR_ADD_TO_CART=.btn-add-to-cart
SUPPLIER_SECOND_SUPPLIER_SELECTOR_CART_URL=/shopping-cart

# ===========================================
# APPLICATION SETTINGS
# ===========================================
HOST=0.0.0.0
PORT=8000
RELOAD=false

# ===========================================
# HOW TO FIND YOUR SELECTOR VALUES
# ===========================================
# 1. Go to your supplier's website in Chrome/Firefox
# 2. Right-click on any element and select "Inspect" or press F12
# 3. Use the element selector tool (cursor icon) to click on elements
# 4. For each field below, note the CSS selector:
#
#   USERNAME FIELD: Look for <input> where you type email/username
#     Example selectors: input#email, input[name="username"], input[type="email"]
#
#   PASSWORD FIELD: Look for <input> where you type password
#     Example selectors: input#password, input[type="password"]
#
#   LOGIN BUTTON: Look for <button> or <input type="submit"> that submits login
#     Example selectors: button#login-btn, button[type="submit"], input[value="Login"]
#
#   SEARCH BOX: Find the site's search input field
#     Example selectors: input#search, input[placeholder="Search products"], .search-input
#
#   SEARCH BUTTON: Button that submits the search
#     Example selectors: button#search, input[value="Search"], .search-btn
#
#   PRODUCT RESULTS: Container that holds all product listings
#     Example selectors: .product-list, .items-grid, .catalog-items
#
#   PRODUCT NAME: Element showing the product title/name
#     Example selectors: .product-name, h3.title, .item-name
#
#   PRODUCT PRICE: Element showing the price
#     Example selectors: .price, .cost, .price-value
#
#   AVAILABILITY: Element showing stock status (In Stock, Out of Stock, etc.)
#     Example selectors: .availability, .stock-status, .inventory
#
#   PRODUCT URL: Link to the product detail page
#     Example selectors: a.product-link, h2 a, .product-title a
#
#   ADD TO CART BUTTON: Button on product page to add to cart
#     Example selectors: .add-to-cart-btn, button[data-action="add-to-cart"], .btn-cart
#
#   CART URL: After logging in, go to your cart and copy the URL path
#     Example values: /cart, /basket, /shopping-cart
#
# ===========================================
# EXAMPLE FOR A REAL SUPPLIER (SOUTHERN GLAZER)
# ===========================================
# UNCOMMENT AND REPLACE WITH YOUR ACTUAL VALUES:
#
# SUPPLIER_SOUTHERN_GLAZER_BASE_URL=https://www.southernglazers.com
# SUPPLIER_SOUTHERN_GLAZER_LOGIN_URL=https://www.southernglazers.com/account/login
# SUPPLIER_SOUTHERN_GLAZER_USERNAME=your_email@company.com
# SUPPLIER_SOUTHERN_GLAZER_PASSWORD=your_secure_password
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_USERNAME=input#email
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PASSWORD=input#password
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_LOGIN_BUTTON=button#sign-in
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_SEARCH_INPUT=input#global-search
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_SEARCH_BUTTON=button#search-btn
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PRODUCT_RESULT=.product-tile
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PRODUCT_NAME=.product-title
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PRODUCT_PRICE=.price
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PRODUCT_AVAILABILITY=.availability
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_PRODUCT_URL=a.product-link
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_ADD_TO_CART=.btn-add-to-cart
# SUPPLIER_SOUTHERN_GLAZER_SELECTOR_CART_URL=/cart
#
# ===========================================
# EXAMPLE FOR ANOTHER REAL SUPPLIER (REPUBLIC NATIONAL)
# ===========================================
# UNCOMMENT AND REPLACE WITH YOUR ACTUAL VALUES:
#
# SUPPLIER_REPUBLIC_NATIONAL_BASE_URL=https://www.rndc.com
# SUPPLIER_REPUBLIC_NATIONAL_LOGIN_URL=https://www.rndc.com/login
# SUPPLIER_REPUBLIC_NATIONAL_USERNAME=your_email@company.com
# SUPPLIER_REPUBLIC_NATIONAL_PASSWORD=your_secure_password
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_USERNAME=input#username
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_PASSWORD=input#password
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_LOGIN_BUTTON=button.login-btn
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_SEARCH_INPUT=input#search-bar
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_SEARCH_BUTTON=button.search-submit
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_PRODUCT_RESULT=.product-item
# SUPPLIER_REPUBLIC_NATIONAL_SELECTOR_PRODUCT_NAME=.product-name
#_REPUBLIC_NATIONAL_SELECTOR_PRODUCT_PRICE=.price-value
#_REPUBLIC_NATIONAL_SELECTOR_PRODUCT_AVAILABILITY=.stock-status
#_REPUBLIC_NATIONAL_SELECTOR_PRODUCT_URL=a.product-link
#_REPUBLIC_NATIONAL_SELECTOR_ADD_TO_CART=.add-to-cart-button
#_REPUBLIC_NATIONAL_SELECTOR_CART_URL=/basket