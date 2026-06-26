import os
import re
from typing import Dict, List, Optional, Type
from dataclasses import dataclass
from .base_adapter import BaseSupplierAdapter, SupplierConfig, ProductCandidate
from .supplier_a import SupplierAAdapter
from .supplier_b import SupplierBAdapter
import logging

logger = logging.getLogger(__name__)

@dataclass
class DiscoveredSupplier:
    """Supplier configuration discovered from environment variables"""
    name: str
    display_name: str
    base_url: str
    login_url: str
    username: str
    password: str
    selectors: Dict[str, str]  # All selector mappings

class SupplierService:
    """Service for managing suppliers configured via environment variables"""

    def __init__(self):
        self._adapters: Dict[str, BaseSupplierAdapter] = {}
        self._suppliers: List[DiscoveredSupplier] = self._load_suppliers_from_env()

        # Registry of adapter types (can be extended)
        self._adapter_types: Dict[str, Type[BaseSupplierAdapter]] = {
            "supplier_a": SupplierAAdapter,
            "supplier_b": SupplierBAdapter
        }

        logger.info(f"Loaded {len(self._suppliers)} suppliers from environment")

    def _load_suppliers_from_env(self) -> List[DiscoveredSupplier]:
        """Discover all suppliers defined in environment variables"""
        suppliers = []
        env_vars = dict(os.environ)

        # Find all unique supplier IDs (e.g., from SOUTHERN_GLAZER in SUPPLIER_SOUTHERN_GLAZER_BASE_URL)
        supplier_ids = set()
        for key in env_vars.keys():
            if key.startswith("SUPPLIER_") and "_BASE_URL" in key:
                # Extract ID: SUPPLIER_SOUTHERN_GLAZER_BASE_URL -> SOUTHERN_GLAZER
                supplier_id = key.replace("SUPPLIER_", "").replace("_BASE_URL", "")
                supplier_ids.add(supplier_id)

        logger.debug(f"Discovered supplier IDs: {supplier_ids}")

        for supplier_id in supplier_ids:
            try:
                # Get basic URLs
                base_url = env_vars.get(f"SUPPLIER_{supplier_id}_BASE_URL")
                login_url = env_vars.get(f"SUPPLIER_{supplier_id}_LOGIN_URL")
                username = env_vars.get(f"SUPPLIER_{supplier_id}_USERNAME")
                password = env_vars.get(f"SUPPLIER_{supplier_id}_PASSWORD")

                # Skip if missing required fields
                if not all([base_url, login_url, username, password]):
                    logger.warning(f"Skipping supplier {supplier_id}: missing required credentials/URLs")
                    continue

                # Get all selectors (10 expected)
                selector_mapping = {
                    "username_selector": f"SUPPLIER_{supplier_id}_SELECTOR_USERNAME",
                    "password_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PASSWORD",
                    "login_button_selector": f"SUPPLIER_{supplier_id}_SELECTOR_LOGIN_BUTTON",
                    "search_input_selector": f"SUPPLIER_{supplier_id}_SELECTOR_SEARCH_INPUT",
                    "search_button_selector": f"SUPPLIER_{supplier_id}_SELECTOR_SEARCH_BUTTON",
                    "product_result_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PRODUCT_RESULT",
                    "product_name_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PRODUCT_NAME",
                    "product_price_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PRODUCT_PRICE",
                    "product_availability_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PRODUCT_AVAILABILITY",
                    "product_url_selector": f"SUPPLIER_{supplier_id}_SELECTOR_PRODUCT_URL",
                    "add_to_cart_selector": f"SUPPLIER_{supplier_id}_SELECTOR_ADD_TO_CART",
                    "cart_url": f"SUPPLIER_{supplier_id}_SELECTOR_CART_URL"  # Note: cart_url is a path, not a selector
                }

                selectors = {}
                missing_selectors = []
                for internal_key, env_key in selector_mapping.items():
                    value = env_vars.get(env_key)
                    if value is None:
                        missing_selectors.append(env_key)
                    else:
                        selectors[internal_key] = value

                if missing_selectors:
                    logger.warning(f"Supplier {supplier_id} missing selectors: {missing_selectors}")
                    # Use sensible defaults for missing ones
                    defaults = {
                        "username_selector": "input[name='username']",
                        "password_selector": "input[name='password']",
                        "login_button_selector": "button[type='submit']",
                        "search_input_selector": "input[name='search']",
                        "search_button_selector": "button[type='submit']",
                        "product_result_selector": ".product-item",
                        "product_name_selector": ".product-name",
                        "product_price_selector": ".price",
                        "product_availability_selector": ".availability",
                        "product_url_selector": "a.product-link",
                        "add_to_cart_selector": ".add-to-cart",
                        "cart_url": "/cart"
                    }
                    for key in missing_selectors:
                        # Map env key back to internal key for default lookup
                        internal_key = [k for k, v in selector_mapping.items() if v == key][0]
                        selectors[internal_key] = defaults.get(internal_key, "")

                # Create display name (convert SOUTHERN_GLAZER -> Southern Glazer)
                display_name = supplier_id.replace("_", " ").title()

                supplier = DiscoveredSupplier(
                    name=supplier_id.lower(),  # Internal name (lowercase)
                    display_name=display_name,
                    base_url=base_url,
                    login_url=login_url,
                    username=username,
                    password=password,
                    selectors=selectors
                )
                suppliers.append(supplier)
                logger.info(f"Loaded supplier: {display_name} ({supplier_id})")

            except Exception as e:
                logger.error(f"Error loading supplier {supplier_id}: {str(e)}")

        return suppliers

    def get_supplier_config(self, supplier_name: str) -> Optional[SupplierConfig]:
        """Get SupplierConfig object for a given supplier name"""
        for supplier in self._suppliers:
            if supplier.name == supplier_name.lower():
                return SupplierConfig(
                    name=supplier.name,
                    display_name=supplier.display_name,
                    base_url=supplier.base_url,
                    login_url=supplier.login_url,
                    username_selector=supplier.selectors["username_selector"],
                    password_selector=supplier.selectors["password_selector"],
                    login_button_selector=supplier.selectors["login_button_selector"],
                    search_input_selector=supplier.selectors["search_input_selector"],
                    search_button_selector=supplier.selectors["search_button_selector"],
                    product_result_selector=supplier.selectors["product_result_selector"],
                    product_name_selector=supplier.selectors["product_name_selector"],
                    product_price_selector=supplier.selectors["product_price_selector"],
                    product_availability_selector=supplier.selectors["product_availability_selector"],
                    product_url_selector=supplier.selectors["product_url_selector"],
                    add_to_cart_selector=supplier.selectors["add_to_cart_selector"],
                    cart_url=supplier.selectors["cart_url"],
                    extra_config={}  # Keep for compatibility
                )
        return None

    def get_adapter(self, supplier_name: str) -> BaseSupplierAdapter:
        """Get or create adapter instance for a supplier"""
        cache_key = supplier_name.lower()

        if cache_key not in self._adapters:
            # Try to find matching adapter type (default to supplier_a for flexibility)
            adapter_type = self._adapter_types.get(supplier_name.lower(), SupplierAAdapter)
            config = self.get_supplier_config(supplier_name)

            if not config:
                raise ValueError(f"Supplier configuration not found for: {supplier_name}")

            self._adapters[cache_key] = adapter_type(config)
            logger.info(f"Created adapter for {supplier_name} using {adapter_type.__name__}")

        return self._adapters[cache_key]

    async def login_supplier(self, supplier_name: str) -> bool:
        """Log in to a supplier using credentials from environment"""
        try:
            adapter = self.get_adapter(supplier_name)
            config = self.get_supplier_config(supplier_name)
            if not config:
                return False

            result = await adapter.login(config.username, config.password)
            return result
        except Exception as e:
            logger.error(f"Login failed for {supplier_name}: {str(e)}")
            return False

    async def search_product(self, supplier_name: str, product_name: str) -> List[dict]:
        """Search for product using supplier config from environment"""
        try:
            adapter = self.get_adapter(supplier_name)
            config = self.get_supplier_config(supplier_name)
            if not config:
                return []

            products = await adapter.search_product(product_name)
            return [
                {
                    "name": p.name,
                    "brand": p.brand,
                    "size": p.size,
                    "price": p.price,
                    "availability": p.availability,
                    "url": p.url,
                    "confidence_score": p.confidence_score
                }
                for p in products
            ]
        except Exception as e:
            logger.error(f"Search failed for {supplier_name}: {str(e)}")
            return []

    async def add_to_cart(self, supplier_name: str, product: dict, quantity: int) -> bool:
        """Add product to cart using supplier config from environment"""
        try:
            adapter = self.get_adapter(supplier_name)
            config = self.get_supplier_config(supplier_name)
            if not config:
                return False

            # Convert dict back to ProductCandidate
            from .base_adapter import ProductCandidate
            product_candidate = ProductCandidate(
                name=product["name"],
                brand=product["brand"],
                size=product["size"],
                price=product["price"],
                availability=product["availability"],
                url=product["url"],
                confidence_score=product["confidence_score"]
            )

            result = await adapter.add_to_cart(product_candidate, quantity)
            return result
        except Exception as e:
            logger.error(f"Add to cart failed for {supplier_name}: {str(e)}")
            return False

    async def get_cart_summary(self, supplier_name: str) -> List[dict]:
        """Get cart summary from supplier"""
        try:
            adapter = self.get_adapter(supplier_name)
            cart_items = await adapter.get_cart_summary()
            return cart_items
        except Exception as e:
            logger.error(f"Get cart failed for {supplier_name}: {str(e)}")
            return []

    async def cleanup_all(self):
        """Cleanup all adapter resources"""
        for adapter in self._adapters.values():
            try:
                await adapter.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up adapter: {str(e)}")
        self._adapters.clear()

# Global instance
supplier_service = SupplierService()