# Liquor Procurement Automation System - Setup Script

This script helps set up the initial database and configuration for the liquor procurement automation system.

## Prerequisites
- Python 3.11+
- PostgreSQL
- Playwright browsers

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd liquor-procurement-automation
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=postgresql://username:password@localhost/liquor_procurement
   SUPPLIER_A_USERNAME=
   SUPPLIER_A_PASSWORD=
   SUPPLIER_B_USERNAME=
   SUPPLIER_B_PASSWORD=
   ```

4. **Initialize the database**
   ```bash
   python -c "
   from app.database import engine, Base
   Base.metadata.create_all(bind=engine)
   print('Database tables created successfully')
   ```

5. **Add initial supplier configurations**
   You can add suppliers through the API at `/api/suppliers/` or directly in the database.

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

   Or using Docker:
   ```bash
   docker-compose up --build
   ```

## Usage

1. Open your browser to `http://localhost:8000`
2. Enter a product name (e.g., "Tito's Vodka 750ml")
3. Enter quantity
4. Optionally select a preferred supplier
5. Click "Search & Add to Cart"
6. Review results and click "Add to Cart" for desired products
7. The system will automatically log into suppliers, search for products, and add them to carts

## Configuration

### Supplier Settings
Each supplier requires CSS selectors for:
- Login form elements (username, password, submit button)
- Search form elements (input, submit button)
- Product result elements (container, name, price, availability, URL)
- Add to cart button
- Cart page URL

These can be configured through the supplier management API or directly in the database.

## Security Notes
- Never commit actual credentials to version control
- Use environment variables or secure secret management for passwords
- In production, use HTTPS and implement proper authentication
- Consider implementing rate limiting to avoid being blocked by supplier sites

## Troubleshooting

### Common Issues
1. **Element not found**: Update CSS selectors in supplier configuration
2. **Login failures**: Verify credentials and check if supplier site changed
3. **Search timeout**: Increase timeout values or check network connectivity
4. **CAPTCHA challenges**: Some suppliers may require manual intervention

### Logs
Check application logs for detailed error messages. In production, consider implementing proper logging to file or external service.