from .base_adapter import BaseSupplierAdapter, SupplierConfig, ProductCandidate
from playwright.async_api import Page
import asyncio
import re
import logging

logger = logging.getLogger(__name__)

class SupplierBAdapter(BaseSupplierAdapter):
    """Adapter for a specific liquor distributor (Supplier B)"""

    def __init__(self, config: SupplierConfig):
        super().__init__(config)

    async def login(self, username: str, password: str) -> bool:
        """Log in to Supplier B's website"""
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

            # Wait for successful login
            try:
                # Wait for elements that indicate successful login
                await page.wait_for_selector("text=Welcome|text=Dashboard|text=Account Overview|.user-menu",
                                           timeout=10000)
                logger.info("Login successful")
                self.logged_in = True
                return True
            except:
                # If we're no longer on the login page, assume success
                current_url = page.url
                if "login" not in current_url.lower():
                    logger.info("Assumed login successful - navigated away from login page")
                    self.logged_in = True
                    return True
                else:
                    logger.error("Login failed - still on login page")
                    return False

        except Exception as e:
            logger.error(f"Login error for {self.config.display_name}: {str(e)}")
            await self.cleanup()
            return False

    async def search_product(self, product_name: str) -> list:
        """Search for a product on Supplier B's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to search for products")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info(f"Searching for '{product_name}' on {self.config.display_name}")

            # Navigate to search
            await page.goto(self.config.base_url, wait_until="networkidle")

            # Enter search term
            await page.fill(self.config.search_input_selector, product_name)

            # Submit search
            await page.click(self.config.search_button_selector)

            # Wait for results
            await page.wait_for_selector(self.config.product_result_selector, timeout=15000)

            # Extract product results
            products = []
            product_elements = await page.query_selector_all(self.config.product_result_selector)

            for element in product_elements[:10]:
                try:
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

                    # Extract brand and size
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

            # Sort by confidence score
            products.sort(key=lambda x: x.confidence_score, reverse=True)
            logger.info(f"Found {len(products)} products for '{product_name}'")
            return products

        except Exception as e:
            logger.error(f"Search error for {self.config.display_name}: {str(e)}")
            return []

    async def add_to_cart(self, product: ProductCandidate, quantity: int) -> bool:
        """Add a product to the cart on Supplier B's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to add to cart")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info(f"Adding {quantity} x '{product.name}' to cart")

            # Navigate to product page
            await page.goto(product.url, wait_until="networkidle")

            # Handle quantity selection if needed
            quantity_selectors = [
                "input[name*='qty']",
                "input[id*='quantity']",
                ".quantity-selector",
                "select[name*='quantity']"
            ]

            for selector in quantity_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        tag_name = await element.evaluate("el => el.tagName")
                        if tag_name.lower() == "select":
                            await element.select_option(str(quantity))
                        else:
                            await element.clear()
                            await element.type(str(quantity))
                        break
                except:
                    continue

            # Find and click add to cart button
            add_to_cart_selectors = [
                self.config.add_to_cart_selector,
                "button:has-text('Add to Basket')",
                "button:has-text('Add To Basket')",
                ".btn-add-to-cart",
                "#add-to-basket",
                "input[value*='Add to Basket']"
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
                raise Exception("Could not find add to basket button")

            # Wait for action to complete
            await page.wait_for_timeout(2000)

            logger.info(f"Successfully added {quantity} x '{product.name}' to cart")
            return True

        except Exception as e:
            logger.error(f"Failed to add product to cart: {str(e)}")
            return False

    async def get_cart_summary(self) -> list:
        """Get current cart contents from Supplier B's website"""
        if not self.logged_in:
            raise Exception("Must be logged in to access cart")

        try:
            page = self.page
            if not page:
                raise Exception("Browser not initialized")

            logger.info("Retrieving cart summary")

            # Navigate to cart
            await page.goto(self.config.cart_url, wait_until="networkidle")

            # Wait for cart to load
            try:
                await page.wait_for_selector(".cart-table, .shopping-cart, .basket-content",
                                           timeout=10000)
            except:
                pass  # Continue anyway

            cart_items = []

            # Try various selectors for cart items
            cart_selectors = [
                ".cart-item",
                ".basket-item",
                ".shopping-cart-item",
                "tr.cart-line-item",
                ".cart-row"
            ]

            items_found = False
            for selector in cart_selectors:
                try:
                    elements = await page.query_selector_all(selector)
                    if elements:
                        items_found = True
                        for element in elements:
                            try:
                                # Extract item details
                                name_element = await element.query_selector(".product-name, .item-name, .name")
                                qty_element = await element.query_selector(".quantity, .qty, .item-quantity")
                                price_element = await element.query_selector(".price, .item-price, .cost")
                                subtotal_element = await element.query_selector(".subtotal, .line-total")

                                name = await name_element.inner_text() if name_element else "Unknown"
                                quantity_text = await qty_element.inner_text() if qty_element else "1"
                                price_text = await price_element.inner_text() if price_element else "0"
                                subtotal_text = await subtotal_element.inner_text() if subtotal_element else "0"

                                quantity_num = int(re.search(r'\d+', quantity_text).group()) if re.search(r'\d+', quantity_text) else 1

                                cart_items.append({
                                    "name": name.strip(),
                                    "quantity": quantity_num,
                                    "unit_price": price_text.strip(),
                                    "subtotal": subtotal_text.strip()
                                })
                            except Exception as e:
                                logger.warning(f"Error parsing cart item: {str(e)}")
                                continue
                        break
                except:
                    continue

            if not items_found:
                # Fallback to table parsing
                try:
                    tables = await page.query_selector_all("table")
                    for table in tables:
                        # Check if this looks like a cart table
                        caption = await table.query_selector("caption")
                        if caption:
                            caption_text = await caption.inner_text()
                            if any(word in caption_text.lower() for word in ["cart", "basket", "order"]):
                                rows = await table.query_selector_all("tbody tr")
                                for row in rows:
                                    cells = await row.query_selector_all("td")
                                    if len(cells) >= 3:
                                        name = await cells[0].inner_text() if cells[0] else "Unknown"
                                        quantity_text = await cells[1].inner_text() if len(cells) > 1 else "1"
                                        price_text = await cells[2].inner_text() if len(cells) > 2 else "0"
                                        subtotal_text = await cells[3].inner_text() if len(cells) > 3 else "0"

                                        quantity_num = int(re.search(r'\d+', quantity_text).group()) if re.search(r'\d+', quantity_text) else 1

                                        cart_items.append({
                                            "name": name.strip(),
                                            "quantity": quantity_num,
                                            "unit_price": price_text.strip(),
                                            "subtotal": subtotal_text.strip()
                                        })
                except Exception as e:
                    logger.warning(f"Error parsing cart table: {str(e)}")

            logger.info(f"Retrieved {len(cart_items)} items from cart")
            return cart_items

        except Exception as e:
            logger.error(f"Error retrieving cart: {str(e)}")
            return []

    def _extract_brand_and_size(self, product_name: str) -> tuple:
        """Extract brand and size information from product name"""
        # Common liquor brands
        common_brands = [
            "Tito's", "Titos", "Grey Goose", "Belvedere", "Ketel One", "Stolichnaya", "Absolut",
            "Smirnoff", "Captain Morgan", "Bacardi", "Jack Daniels", "Jameson", "Johnnie Walker",
            "Chivas Regal", "Glenfiddich", "Macallan", "Patron", "Don Julio", "Jose Cuervo",
            "Bombay Sapphire", "Tanqueray", "Hendricks", "Ciroc", "Effen", "Grey Goose"
        ]

        # Common size patterns
        size_patterns = [
            r'(\d+\.?\d*\s*ml)',
            r'(\d+\.?\d*\s*l)',
            r'(\d+\.?\d*\s*oz)',
            r'(\d+\.?\d*\s*cl)',
            r'(\d+\.?\d*\s*pint)',
            r'(\d+\.?\d*\s*fifth)',
            r'(\d+\.?\d*\s*handle)',
            r'(\d+\.?\d*\s*handle)',  # Duplicate for emphasis
            r'(\d+\.?\d*\s*handle)'
        ]

        brand_found = None
        size_found = None

        # Find brand
        product_lower = product_name.lower()
        for brand in common_brands:
            if brand.lower() in product_lower:
                brand_found = brand
                break

        # Find size
        for pattern in size_patterns:
            match = re.search(pattern, product_name, re.IGNORECASE)
            if match:
                size_found = match.group(1)
                break

        return brand_found or "Unknown", size_found or "Unknown"