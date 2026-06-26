# CartPilot: Liquor Procurement Automation System 🛒

CartPilot is an automated robotic process automation (RPA) and web scraping solution built to streamline liquor procurement. It allows businesses to automatically search for products across multiple distributor portals, compare results (like stock and pricing), and autonomously add selected items to the carts of preferred suppliers.

![CartPilot Preview](frontend/index.html) <!-- Replace with actual screenshot later -->

## ✨ Features

* **Multi-Supplier Search**: Query multiple distributor portals simultaneously to find the best prices and availability.
* **Intelligent Product Matching**: Uses fuzzy logic and brand/size heuristics to ensure accurate product mapping across different supplier catalogs.
* **Automated Checkout Preparation**: Headless browser automation (via Playwright) logs into supplier portals and automatically adds the desired quantities to your cart.
* **Responsive Web Interface**: A sleek, modern UI for entering procurement requests and reviewing search results.
* **Extensible Architecture**: Easily add new suppliers by writing a simple JSON configuration or subclassing the base Python adapter.

---

## 🚀 Quickstart Guide

### Prerequisites
- Python 3.10+
- [Git](https://git-scm.com/)
- (Optional) PostgreSQL, though it falls back to SQLite by default.

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/cartpilot.git
cd cartpilot
```

### 2. Install dependencies
```bash
# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate

# Install required Python packages
pip install -r requirements.txt

# Install Playwright browser binaries
python -m playwright install chromium
```

### 3. Environment Configuration
Create your local environment file by copying the provided example. **Do not commit `.env` to version control.**

```bash
cp .env.example .env
```

Edit the `.env` file to include your database configuration and actual supplier login credentials:
```env
# Example SQLite config (or use Postgres)
# DATABASE_URL=sqlite:///./liquor_procurement.db

# Add your supplier portal credentials here
SUPPLIER_A_USERNAME=your_email@example.com
SUPPLIER_A_PASSWORD=your_secure_password
```

### 4. Initialize Database
Run the setup script to create database tables and insert initial dummy supplier configurations.
```bash
python init_db.py
```

### 5. Start the Application
You can run the full system using the provided runner script:
```bash
python run.py
```
*(Alternatively, run the Uvicorn server directly: `uvicorn app.main:app --reload`)*

Open your browser and navigate to **[http://localhost:8000](http://localhost:8000)** to access the CartPilot dashboard.

---

## 🛠️ Configuration & Customization

### Adding New Suppliers
You can add suppliers through the API (`/api/suppliers/`) or modify the database directly. Each supplier requires specific CSS selectors to teach the Playwright bot how to navigate their site.

**Required Selectors:**
- Login Form: `username_selector`, `password_selector`, `login_button_selector`
- Search Form: `search_input_selector`, `search_button_selector`
- Product Data: `product_result_selector`, `product_name_selector`, `product_price_selector`, `add_to_cart_selector`

For a complete guide on how to find and configure these selectors, refer to the `SELECTOR_GUIDE.md` file included in this repository.

### Docker Support
You can easily deploy CartPilot via Docker.
```bash
docker-compose up --build
```

## 🔒 Security Best Practices
- **Credentials:** The `.env` file is heavily `.gitignore`d. **Never** hardcode or commit supplier passwords.
- **Portals:** Implement rate-limiting or randomized delays (jitter) if running high-volume searches to avoid triggering anti-bot mechanisms on distributor websites.

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.