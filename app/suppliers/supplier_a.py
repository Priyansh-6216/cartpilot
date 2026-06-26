from .base_adapter import BaseSupplierAdapter, SupplierConfig, ProductCandidate
from playwright.async_api import Page
import asyncio
import re
import logging

logger = logging.getLogger(__name__)

class SupplierAAdapter(BaseSupplierAdapter):
    """Adapter for a specific liquor distributor (Supplier A)"""

    def __init__(self, config: SupplierConfig):
        super().__init__(config)

    async def login(self, username: str, password: str) -> bool:
        """Log in to Supplier A's website"""
        try:
            await self.initialize_browser()
            page = self.page

            if not page:
                raise Exception("Browser not initialized")

            logger.info(f"Navigating to login page: {self.config.login_url}")
            await page.goto(self.config.login_url, wait_until="networkidle")

            # Fill in login form
            await page.fill(self.config.username_selector, username)
            await page.fill(self.config.password_selector, password)

            # Click login button
            await page.click(self.config.login_button_selector)

            # Wait for successful login (adjust selector based on actual site)
            try:
                # Wait for either a welcome message or dashboard element
                await page.wait_for_selector("text=Welcome, .*|text=Dashboard|text=My Account",
                                           timeout=10000)
                logger.info("Login successful")
                self.logged_in = True
                return True
            except:
                # Check if we're still on login page (indicating failure)
                if await page.query_selector(self.config.username_selector):
                    logger.error("Login failed - still on login page")
                    return False
                else:
                    # Assume success if we've moved away from login page
                    logger.info("Assumed login successful - navigated away from login page")
                    self.logged_in = True
                    return True

        except Exception as e:
            logger.error(f"Login error for {self.config.display_name}: {str(e)}")
            await self.cleanup()
            return False

    async def search_product(self, product_name: str) -> List[ProductCandidate]:
        """Search for a product on Supplier A's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to search for products")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info(f"Searching for '{product_name}' on {self.config.display_name}")

            # Navigate to search page or use site search
            await page.goto(self.config.base_url, wait_until="networkidle")

            # Enter search term
            await page.fill(self.config.search_input_selector, product_name)

            # Submit search
            await page.click(self.config.search_button_selector)

            # Wait for results to load
            await page.wait_for_selector(self.config.product_result_selector, timeout=15000)

            # Extract product results
            products = []
            product_elements = await page.query_selector_all(self.config.product_result_selector)

            for element in product_elements[:10]:  # Limit results
                try:
                    # Extract product details
                    name_element = await element.query_selector(self.config.product_name_selector)
                    price_element = await element.query_selector(self.config.product_price_selector)
                    availability_element = await element.query_selector(self.config.product_availability_selector)
                    url_element = await element.query_selector(self.config.product_url_selector)

                    name = await name_element.inner_text() if name_element else "Unknown Product"
                    price = await price_element.inner_text() if price_element else "Price not available"
                    availability = await availability_element.inner_text() if availability_element else "Availability unknown"
                    url = await url_element.get_attribute("href") if url_element else ""

                    # Make URL absolute if needed
                    if url and not url.startswith("http"):
                        if url.startswith("/"):
                            url = f"{self.config.base_url.rstrip('/')}{url}"
                        else:
                            url = f"{self.config.base_url}/{url}"

                    # Calculate confidence score
                    confidence = await self.calculate_match_score(product_name, name)

                    # Extract brand and size from product name (simplified)
                    brand, size = self._extract_brand_and_size(name)

                    product = ProductCandidate(
                        name=name.strip(),
                        brand=brand,
                        size=size,
                        price=price.strip(),
                        availability=availability.strip(),
                        url=url,
                        confidence_score=confidence
                    )
                    products.append(product)

                except Exception as e:
                    logger.warning(f"Error parsing product element: {str(e)}")
                    continue

            # Sort by confidence score (highest first)
            products.sort(key=lambda x: x.confidence_score, reverse=True)
            logger.info(f"Found {len(products)} products for '{product_name}'")
            return products

        except Exception as e:
            logger.error(f"Search error for {self.config.display_name}: {str(e)}")
            return []

    async def add_to_cart(self, product: ProductCandidate, quantity: int) -> bool:
        """Add a product to the cart on Supplier A's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to add to cart")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info(f"Adding {quantity} x '{product.name}' to cart")

            # Navigate to product page
            await page.goto(product.url, wait_until="networkidle")

            # Look for quantity input if it exists
            quantity_selectors = [
                "input[name*='quantity']",
                "input[id*='quantity']",
                ".quantity-input",
                "#qty"
            ]

            quantity_set = False
            for selector in quantity_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        await element.clear()
                        await element.type(str(quantity))
                        quantity_set = True
                        break
                except:
                    continue

            if not quantity_set:
                logger.warning("Could not find quantity selector, assuming single item")

            # Look for add to cart button
            add_to_cart_selectors = [
                self.config.add_to_cart_selector,
                "button:has-text('Add to Cart')",
                "button:has-text('Add To Cart')",
                "input[value*='Add to Cart']",
                ".add-to-cart-btn",
                "#add-to-cart"
            ]

            clicked = False
            for selector in add_to_cart_selectors:
                try:
                    await page.click(selector, timeout=5000)
                    clicked = True
                    break
                except:
                    continue

            if not clicked:
                raise Exception("Could not find or click add to cart button")

            # Wait for confirmation (could be toast message, cart update, etc.)
            await page.wait_for_timeout(2000)  # Brief wait for action to register

            logger.info(f"Successfully added {quantity} x '{product.name}' to cart")
            return True

        except Exception as e:
            logger.error(f"Failed to add product to cart: {str(e)}")
            return False

    async def get_cart_summary(self) -> List[dict]:
        """Get current cart contents from Supplier A's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to access cart")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info("Retrieving cart summary")

            # Navigate to cart page
            await page.goto(self.config.cart_url, wait_until="networkidle")

            # Wait for cart items to load
            try:
                await page.wait_for_selector(".cart-item, .shopping-cart-item, [data-cart-item]",
                                           timeout=10000)
            except:
                # If no specific selector, we'll try to parse what we can
                pass

            cart_items = []

            # Try to extract cart items (implementation depends on site structure)
            cart_item_selectors = [
                ".cart-item",
                ".shopping-cart-item",
                "[data-cart-item]",
                ".cart-row",
                ".basket-item"
            ]

            items_found = False
            for selector in cart_item_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        items_found = True
                        for element in elements:
                            try:
                                name_element = await element.query_selector(".item-name, .product-name, [data-name]")
                                qty_element = await element.query_selector(".item-quantity, .quantity, [data-quantity]")
                                price_element = await element.query_selector(".item-price, .price, [data-price]")

                                name = await name_element.inner_text() if name_element else "Unknown"
                                quantity = await qty_element.inner_text() if qty_element else "1"
                                price = await price_element.inner_text() if price_element else "0"

                                cart_items.append({
                                    "name": name.strip(),
                                    "quantity": int(re.search(r'\d+', quantity).group()) if re.search(r'\d+', quantity) else 1,
                                    "price": price.strip()
                                })
                            except:
                                continue
                        break
                except:
                    continue

            if not items_found:
                # Fallback: try to find any table or list that might represent cart
                tables = await page.query_selector_all("table")
                for table in tables:
                    rows = await table.query_selector_all("tr")
                    if len(rows) > 1:  # More than just header
                        for row in rows[1:]:  # Skip header
                            cells = await row.query_selector_all("td")
                            if len(cells) >= 2:
                                name = await cells[0].inner_text() if cells[0] else "Unknown"
                                quantity_text = await cells[1].inner_text() if len(cells) > 1 else "1"
                                price_text = await cells[2].inner_text() if len(cells) > 2 else "0"

                                try:
                                    quantity = int(re.search(r'\d+', quantity_text).group()) if re.search(r'\d+', quantity_text) else 1
                                except:
                                    quantity = 1

                                cart_items.append({
                                    "name": name.strip(),
                                    "quantity": quantity,
                                    "price": price_text.strip()
                                })

            logger.info(f"Retrieved {len(cart_items)} items from cart")
            return cart_items

        except Exception as e:
            logger.error(f"Error retrieving cart: {str(e)}")
            return []

    def _extract_brand_and_size(self, product_name: str) -> tuple:
        """Extract brand and size information from product name"""
        # This is a simplified implementation - in reality, this would be more sophisticated
        # and might use a database of known brands and sizes

        # Common liquor brands (simplified list)
        common_brands = [
            "Tito's", "Titos", "Grey Goose", "Belvedere", "Ketel One", "Stolichnaya", "Stoli",
            "Absolut", "Smirnoff", "Captain Morgan", "Bacardi", "Jack Daniels", "Jameson",
            "Johnnie Walker", "Chivas Regal", "Glenfiddich", "Macallan", "Patron", "Don Julio",
            "Jose Cuervo", "Bombay Sapphire", "Tanqueray", "Hendricks", "Grey Goose", "Ciroc"
        ]

        # Common sizes
        size_patterns = [
            r'(\d+\.?\d*\s*(?:ml|ML|Milliliter))',
            r'(\d+\.?\d*\s*(?:l|L|Liter))',
            r'(\d+\.?\d*\s*(?:oz|OZ|Ounce))',
            r'(\d+\.?\d*\s*(?:cl|CL|Centiliter))',
            r'(\d+\.?\d*\s*(?:pint|PINT))',
            r'(\d+\.?\d*\s*(?:fifth|FIFTH))',
            r'(\d+\.?\d*\s*(?:handle|HANDLE))',
            r'(\d+\.?\d*\s*(?:handle|HANDLE))',
            r'(\d+\.?\d*\s*(?:handle|HANDLE))'
        ]

        brand_found = None
        size_found = None

        # Try to find brand
        for brand in common_brands:
            if brand.lower() in product_name.lower():
                brand_found = brand
                break

        # Try to find size
        for pattern in size_patterns:
            match = re.search(pattern, product_name, re.IGNORECASE)
            if match:
                size_found = match.group(1)
                break

        return brand_found or "Unknown", size_found or "Unknown"