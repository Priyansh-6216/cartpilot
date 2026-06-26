# SELECTOR FINDING GUIDE FOR YOUR SUPPLIERS

## 🔍 How to Find CSS Selectors (Step-by-Step)

Follow these steps for **each supplier's website** to get the exact selector values needed:

### 1. **Open Developer Tools**
- Go to the supplier's website in **Google Chrome** or **Firefox**
- Press **F12** or right-click → "Inspect"
- Click the **element selector icon** (cursor over a square) in the top-left of DevTools

### 2. **For Each Element Below, Click It & Note the Selector**

#### 📝 **LOGIN PAGE ELEMENTS** (Visit the login URL directly)
Find these on the login page:
1. **Username/Email Field**: 
   - Click the username/email input box
   - Look in DevTools for the highlighted element
   - Copy what appears in the "Elements" panel (e.g., `input#email`, `input[name="username"]`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_USERNAME=`

2. **Password Field**:
   - Click the password input box
   - Copy the selector (e.g., `input#password`, `input[type="password"]`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_PASSWORD=`

3. **Login Button**:
   - Click the "Sign In"/"Login" button
   - Copy the selector (e.g., `button#submit`, `button[type="submit"]`, `.login-btn`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_LOGIN_BUTTON=`

#### 🔍 **SEARCH PAGE ELEMENTS** (After logging in, go to search)
Find these on the product search page:
4. **Search Input Field**:
   - Click the search box where you type product names
   - Copy the selector (e.g., `input#search`, `input[placeholder="Search products"]`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_SEARCH_INPUT=`

5. **Search Button**:
   - Click the search/submit button (magnifying glass or "Search" button)
   - Copy the selector (e.g., `button#search`, `input[value="Search"]`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_SEARCH_BUTTON=`

#### 📦 **PRODUCT RESULTS PAGE ELEMENTS**
Find these on the search results page:
6. **Product Result Container**:
   - Right-click on one product item → "Inspect"
   - Look for the outer container (often a `div` or `li`)
   - Copy a selector that uniquely identifies product items (e.g., `.product-item`, `.item`, `[data-product]`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_PRODUCT_RESULT=`

7. **Product Name Element**:
   - Within a product item, click the product name/title
   - Copy the selector (e.g., `.product-name`, `h3.title`, `.item-name`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_PRODUCT_NAME=`

8. **Product Price Element**:
   - Within a product item, click the price display
   - Copy the selector (e.g., `.price`, `.cost`, `.price-value`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_PRODUCT_PRICE=`

9. **Availability/Stock Status**:
   - Within a product item, find "In Stock"/"Out of Stock" indicator
   - Copy the selector (e.g., `.availability`, `.stock-status`, `.inventory`)
   - **Paste this as**: `SUPPLIER_*_SELECTOR_PRODUCT_AVAILABILITY=`

10. **Product Link**:
    - Within a product item, click the product title/image (usually links to product detail)
    - Copy the selector for the link (e.g., `a.product-link`, `h2 a`, `.product-title a`)
    - **Paste this as**: `SUPPLIER_*_SELECTOR_PRODUCT_URL=`

#### 🛒 **PRODUCT DETAIL PAGE ELEMENTS**
Find these on an individual product page:
11. **Add to Cart Button**:
    - On a product detail page, click the "Add to Cart" button
    - Copy the selector (e.g., `.add-to-cart-button`, `button[data-action="add-to-cart"]`, `#add-to-cart`)
    - **Paste this as**: `SUPPLIER_*_SELECTOR_ADD_TO_CART=`

#### 🛍️ **CART PAGE ELEMENT**
12. **Cart URL**:
    - After adding an item to cart, go to your cart page
    - Look at the browser's address bar
    - Copy the **path** after the domain (e.g., if URL is `https://shop.example.com/cart`, use `/cart`)
    - **Paste this as**: `SUPPLIER_*_SELECTOR_CART_URL=`

## 🎯 SPECIFIC GUIDANCE FOR YOUR TWO SUPPLIERS

### SUPPLIER 1: SG Proof (https://shop.sgproof.com/)
**Likely URL Structure:**
- Base: `https://shop.sgproof.com/`
- Login: Probably `https://shop.sgproof.com/login` (try this first)
- After login, look for search functionality in header/navigation

**Common Selectors for Similar Sites:**
- Username: `input#email` or `input[type="email"]`
- Password: `input#password` or `input[type="password"]`
- Login Button: `button[type="submit"]` or `.login-btn`
- Search: `input#search` or `.search-input`
- Search Button: `button[type="submit"]` or `.search-btn`
- Product Items: `.product-card`, `.product-item`, `.item`
- Product Name: `.product-title`, `.product-name`, `h3`
- Price: `.price`, `.cost`, `.price-value`
- Availability: `.stock-status`, `.availability`, `.inventory`
- Product Link: `a.product-link`, `.product-title a`
- Add to Cart: `.btn-add-to-cart`, `button[data-action="add-to-cart"]`
- Cart URL: `/cart` or `/basket`

### SUPPLIER 2: Andrews Distributing Beer & Spirits 
**You provided:** `https://shopbeerandspirits.andrewsdistributing.com/s/login/`
- This IS the login URL, so:
  - Login URL: `https://shopbeerandspirits.andrewsdistributing.com/s/login/`
  - Base URL: Likely `https://shopbeerandspirits.andrewsdistributing.com/` (remove `/s/login/`)

**Common Selectors for Salesforce Commerce Cloud Sites** (this appears to be):
- Username: `input#username` or `input[name="username"]`
- Password: `input#password` or `input[name="password"]`
- Login Button: `.login-btn`, `button.submit`
- Search: `input#search-term`, `.search-input`
- Search Button: `.search-button`
- Product Items: `.product-tile`, `.product-item`
- Product Name: `.product-name`, `.product-title`
- Price: `.price-sales`, `.price-standard`
- Availability: `.availability`, `.stock-status`
- Product Link: `.product-name a`, `.image a`
- Add to Cart: `.add-to-cart`, `.btn-primary`
- Cart URL: `/cart` or `/basket`

## 🚀 NEXT STEPS FOR YOU:

1. **Update your .env file** with the base/login URLs I've already added
2. **For each supplier:**
   - Go to their login page
   - Use F12 + element selector to get the 3 login selectors (username, password, button)
   - Go to search page (after login)
   - Get the 2 search selectors (input, button)
   - Go to search results
   - Get the 5 result selectors (container, name, price, availability, link)
   - Go to product detail page
   - Get the "Add to Cart" selector
   - Go to cart page
   - Get the cart URL path
3. **Replace the placeholder values** in your .env file with what you find
4. **Run**: `python run.py`
5. **Visit**: `http://localhost:8000`

## 💡 PRO TIPS:
- If a selector doesn't work, try alternatives (e.g., if `input#email` fails, try `input[name="email"]`)
- The system will use the first matching element it finds
- You can test selectors in DevTools console: `document.querySelector("YOUR_SELECTOR_HERE")`
- If you get stuck on any selector, just tell me which element and what you see in DevTools - I'll help you craft the exact selector!

Would you like me to:
1. Help you interpret what you see in DevTools for any specific element?
2. Provide a test script to validate selectors before running the full system?
3. Explain any part of this process in more detail?

Just let me know where you're getting stuck or what you observe when inspecting the elements! 🔍