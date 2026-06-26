# Liquor Store Supplier Automation System

## Context
Liquor store managers currently need to manually log into multiple distributor websites, search for products, and add them to carts - a repetitive and time-consuming process. This system automates that workflow by providing a single interface where users enter product names and quantities once, and the system automatically logs into configured distributor websites, searches for products, and adds them to carts.

## Approach
Given the clarified requirements (2 supplier websites requiring web scraping, Python/FastAPI backend, web application deployment), I'll build a focused automation system with:

1. **Backend API** (FastAPI) - Handles product search requests, coordinates supplier automation
2. **Supplier Adapters** (Playwright) - Encapsulate login/search/cart logic for each distributor
3. **Product Matching Logic** - Finds best product matches across suppliers based on name, size, SKU
4. **Authentication Management** - Secure credential handling via environment variables
5. **Web Interface** - Simple HTML/Tailwind form for product entry and results display
6. **Database** (PostgreSQL) - Store supplier configurations, product mappings, order history

## Critical Files to Create

### Backend (`/app/`)
- `main.py` - FastAPI application entry point
- `suppliers/` - Supplier-specific adapter modules
  - `__init__.py` - Supplier registry
  - `base.py` - Abstract base class for supplier adapters
  - `supplier_a.py` - First supplier adapter (Playwright-based)
  - `supplier_b.py` - Second supplier adapter (Playwright-based)
- `services/` - Business logic services
  - `product_matcher.py` - Logic for matching products across suppliers
  - `auth_manager.py` - Secure credential handling
- `database/` - Database models and connection
  - `models.py` - SQLAlchemy models
  - `database.py` - Database connection/session management
- `api/` - API route definitions
  - `routes.py` - Product search and order endpoints
- `utils/` - Utility functions
  - `playwright_helper.py` - Shared Playwright utilities

### Frontend (`/frontend/`)
- `index.html` - Main interface with product entry form
- `style.css` - Tailwind CSS styling
- `app.js` - Frontend JavaScript for API interactions

### Configuration & Deployment
- `docker-compose.yml` - Multi-container setup (app, database)
- `Dockerfile` - Container for the FastAPI application
- `requirements.txt` - Python dependencies
- `.env.example` - Template for environment variables
- `suppliers.yaml` - Supplier configuration (enabled/disabled, selectors, etc.)

### Automation Logic
Each supplier adapter will implement:
1. `login()` - Handle supplier website authentication
2. `search_product(product_name)` - Search for product and return candidates
3. `add_to_cart(product, quantity)` - Add selected product to cart
4. `get_cart_summary()` - Retrieve current cart contents

### Product Matching Algorithm
For each product search:
1. Normalize product names (remove extra spaces, standardize units)
2. Match on product name/brand
3. Match on bottle size (750ml, 1L, etc.)
4. Match on SKU/distributor product code if available
5. Return ranked matches with confidence scores

### Security Considerations
- Supplier credentials stored only in environment variables
- Session cookies managed by Playwright contexts
- No credential logging or exposure in API responses
- HTTPS recommended for production deployment

## Implementation Phases

### Phase 1: Core Infrastructure
- Set up FastAPI project structure
- Configure PostgreSQL database
- Create basic supplier adapter interface
- Implement simple HTML form interface

### Phase 2: Supplier Integration
- Implement Supplier A adapter (login, search, add to cart)
- Implement Supplier B adapter (login, search, add to cart)
- Create product matching service
- Add basic error handling and logging

### Phase 3: Integration & UI
- Connect API endpoints to supplier adapters
- Create frontend to submit product requests and display results
- Implement session management for supplier logins
- Add basic error handling and loading states

### Phase 4: Refinement & Deployment
- Add Docker configuration
- Create docker-compose for easy deployment
- Implement configuration management
- Add basic test suite
- Document deployment process

## Verification Approach
1. Unit tests for product matching logic
2. Integration tests for each supplier adapter (against test pages if available)
3. End-to-end testing of the complete workflow:
   - User submits product request via web app
   - System logs into both suppliers
   - System searches for product on each site
   - System identifies best matches
   - System adds products to carts
   - System returns success/failure summary

## Open Questions for Clarification
1. Do we have access to test/staging environments for the supplier websites, or should we design against known public distributor sites?
2. Are there specific anti-bot measures (CAPTCHAs, rate limiting) we need to handle for these supplier sites?
3. Should the system maintain persistent login sessions, or login fresh for each request?
4. What level of product matching accuracy is acceptable before requiring manual verification?