# Liquor Procurement Automation System
## A Complete Solution for Automating Distributor Orders

### Overview
This system automates the process of ordering liquor products from multiple distributors through a single web interface. Instead of manually logging into each distributor's website, searching for products, and adding them to carts, store managers can now enter product names and quantities once, and the system handles the rest.

### Key Features

#### 1. **Supplier Automation**
- Uses Playwright for reliable web automation
- Handles login, product search, and add-to-cart operations
- Manages browser sessions efficiently
- Supports multiple distributors with individual configurations

#### 2. **Intelligent Product Matching**
- Advanced fuzzy matching algorithm
- Brand and size extraction for better accuracy
- Confidence scoring (0-100%) for match quality
- Fallback mechanisms for uncertain matches

#### 3. **Secure Credential Management**
- Credentials stored in environment variables
- Never hardcoded or exposed in code
- Session-based authentication to minimize login frequency

#### 4. **Modern Technology Stack**
- **Backend**: FastAPI (Python) - High performance, automatic API docs
- **Automation**: Playwright - Reliable browser automation
- **Database**: PostgreSQL - Robust data persistence
- **Frontend**: HTML/TailwindCSS - Clean, responsive interface
- **Deployment**: Docker - Consistent environments

#### 5. **Extensible Design**
- Abstract base class for easy supplier integration
- Plugin-like architecture for adding new distributors
- Configurable selectors for adapting to website changes
- Comprehensive error handling and logging

### System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Web Interface │    │   API Layer      │    │  Supplier Service  │
│  (HTML/Tailwind)├────►   (FastAPI)     ├────►   (Orchestrator)  ├────────┐
└─────────────────┘    └──────────────────┘    └──────────────────┘     │
                                   │                                │
                                   ▼                                ▼
                           ┌──────────────────┐             ┌──────────────────┐
                           │   Product        │             │  Supplier A      │
                           │   Matcher        │             │  (Playwright)    │
                           └──────────────────┘             └──────────────────┘
                                   │                                │
                                   ▼                                ▼
                           ┌──────────────────┐             ┌──────────────────┐
                           │  Database Layer  │             │  Supplier B      │
                           │ (PostgreSQL/SQL) │             │  (Playwright)    │
                           └──────────────────┘             └──────────────────┘
```

### Core Components

#### 1. **Supplier Adapters** (`app/suppliers/`)
- **BaseAdapter**: Abstract base class defining the interface
- **SupplierA/BAdapter**: Concrete implementations for specific distributors
- **SupplierService**: Manages adapter instances and operations

#### 2. **Product Matching** (`app/services/product_matcher.py`)
- Advanced string matching algorithms
- Brand and size extraction from product names
- Confidence scoring system
- Multi-supplier result consolidation

#### 3. **API Layer** (`app/api/`)
- **Products**: Search and order endpoints
- **Suppliers**: CRUD operations for distributor configuration
- **Pages**: Serves the frontend interface

#### 4. **Data Layer** (`app/database/`)
- SQLAlchemy models for persistence
- Connection management
- Migration-ready schema

#### 5. **Frontend** (`frontend/`)
- Responsive HTML interface
- Tailwind CSS for styling
- Vanilla JavaScript for API interactions
- Real-time feedback and loading states

### Installation & Setup

#### Prerequisites
- Python 3.11+
- PostgreSQL
- Docker (optional, for containerized deployment)

#### Quick Start
```bash
# 1. Clone the repository
git clone <repository-url>
cd liquor-procurement-automation

# 2. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 3. Configure environment
cp .env.example .env
# Edit .env with your database credentials and supplier info

# 4. Initialize database
python init_db.py

# 5. Run the application
python run.py
# OR using Docker
docker-compose up --build

# 6. Access the interface
Open http://localhost:8000 in your browser
```

### Usage Workflow

1. **Access the Interface**: Navigate to `http://localhost:8000`
2. **Enter Product Details**: 
   - Product Name (e.g., "Tito's Vodka 750ml")
   - Quantity (default: 1)
   - Optional: Preferred Supplier
3. **Search**: Click "Search & Add to Cart"
4. **Review Results**: See matches from all configured suppliers
5. **Add to Cart**: Click "Add to Cart" on desired products
6. **System automates**:
   - Logs into selected supplier(s)
   - Searches for the product
   - Identifies best match
   - Adds specified quantity to cart
   - Returns success/failure status

### Configuration

#### Adding New Suppliers
1. Use the `/api/suppliers/` endpoint to create a new supplier
2. Configure CSS selectors for:
   - Login form (username, password, submit)
   - Search form (input, button)
   - Product results (container, name, price, availability, URL)
   - Add to cart button
   - Cart page URL
3. Enable the supplier in the system

#### Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- Supplier credentials: `SUPPLIER_{NAME}_USERNAME` and `SUPPLIER_{NAME}_PASSWORD`
- Server settings: `HOST`, `PORT`, `RELOAD`

### API Endpoints

#### Product Operations
- `POST /api/products/search` - Search for products across suppliers
- `POST /api/products/order` - Place an order with best-match supplier

#### Supplier Management
- `GET /api/suppliers/` - List all suppliers
- `POST /api/suppliers/` - Add new supplier
- `PUT /api/suppliers/{id}` - Update supplier
- `DELETE /api/suppliers/{id}` - Delete supplier
- `POST /api/suppliers/{id}/test-connection` - Test login credentials

### Customization

#### Adjusting Matching Sensitivity
Modify the threshold in `app/api/products.py` line:
```python
if not best_match or best_score < 50:  # Change 50 to adjust sensitivity
```

#### Adding Supplier-Specific Logic
Override methods in supplier adapter classes:
- Custom login handling special cases
- Site-specific navigation or interaction patterns
- Specialized data extraction for complex product listings

### Security Considerations

1. **Credential Security**:
   - Never hardcode credentials
   - Use environment variables or secret managers
   - Consider encrypting sensitive data in database

2. **Rate Limiting**:
   - Implement delays between requests
   - Respect supplier website terms of service
   - Add random delays to avoid bot detection

3. **Data Protection**:
   - Use HTTPS in production
   - Implement proper authentication for admin functions
   - Regularly backup database

### Performance Considerations

1. **Browser Management**:
   - Reuse browser instances when possible
   - Proper cleanup of resources
   - Headless mode for production

2. **Caching Opportunities**:
   - Cache frequent product searches
   - Store supplier selectors in memory
   - Pre-warm browser sessions

3. **Scalability**:
   - Horizontal scaling with multiple instances
   - Database connection pooling
   - Asynchronous operations for non-blocking I/O

### Testing

Run the test suite:
```bash
python test_basic.py
```

### Future Enhancements

1. **Advanced Features**:
   - Price comparison and optimization
   - Inventory level tracking
   - Automated reordering based on thresholds
   - Purchase history and analytics

2. **Integration Improvements**:
   - Webhook support for order confirmations
   - Email notifications for order status
   - Integration with accounting software

3. **UI/UX Enhancements**:
   - Shopping cart persistence
   - Order history visualization
   - Supplier performance metrics

### Support & Maintenance

- **Logging**: Comprehensive logging for troubleshooting
- **Error Handling**: Graceful degradation and informative error messages
- **Documentation**: Auto-generated API docs at `/docs`
- **Community**: Designed for easy extension and customization

### License
This project is designed for internal business use. Please ensure compliance with all distributor terms of service and applicable regulations when automating interactions with supplier websites.

---

**Ready to streamline your liquor store ordering process?** 
Run the demo with `python demo.py` to see the system in action!