from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from playwright.async_api import async_playwright, Browser, Page
import asyncio

@dataclass
class ProductCandidate:
    """Represents a potential product match from a supplier"""
    name: str
    brand: Optional[str] = None
    size: Optional[str] = None
    price: Optional[str] = None
    availability: Optional[str] = None
    url: Optional[str] = None
    confidence_score: int = 0  # 0-100, higher is better match

@dataclass
class SupplierConfig:
    """Configuration for a supplier"""
    name: str
    display_name: str
    base_url: str
    login_url: str
    username_selector: str
    password_selector: str
    login_button_selector: str
    search_input_selector: str
    search_button_selector: str
    product_result_selector: str
    product_name_selector: str
    product_price_selector: str
    product_availability_selector: str
    product_url_selector: str
    add_to_cart_selector: str
    cart_url: str
    extra_config: Optional[Dict[str, Any]] = None  # For supplier-specific settings

class BaseSupplierAdapter(ABC):
    """Abstract base class for supplier adapters"""

    def __init__(self, config: SupplierConfig):
        self.config = config
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.logged_in = False
        self._playwright = None

    async def initialize_browser(self):
        """Initialize the Playwright browser"""
        if self._playwright is None:
            self._playwright = await async_playwright().start()
            self.browser = await self._playwright.chromium.launch(
                headless=True,  # Set to False for debugging
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
            self.page = await self.browser.new_page()

            # Set viewport and user agent for better compatibility
            await self.page.set_viewport_size({"width": 1280, "height": 720})
            await self.page.set_user_agent(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            )

    async def cleanup(self):
        """Clean up browser resources"""
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()
        self.browser = None
        self.page = None
        self._playwright = None
        self.logged_in = False

    @abstractmethod
    async def login(self, username: str, password: str) -> bool:
        """Log in to the supplier website"""
        pass

    @abstractmethod
    async def search_product(self, product_name: str) -> List[ProductCandidate]:
        """Search for a product and return candidates"""
        pass

    @abstractmethod
    async def add_to_cart(self, product: ProductCandidate, quantity: int) -> bool:
        """Add a product to the cart"""
        pass

    @abstractmethod
    async def get_cart_summary(self) -> List[dict]:
        """Get current cart contents"""
        pass

    async def calculate_match_score(self, target: str, candidate: str) -> int:
        """
        Calculate a similarity score between target and candidate product names
        Returns a score from 0-100
        """
        if not target or not candidate:
            return 0

        target_lower = target.lower().strip()
        candidate_lower = candidate.lower().strip()

        # Exact match
        if target_lower == candidate_lower:
            return 100

        # Check if one contains the other
        if target_lower in candidate_lower:
            return 90
        if candidate_lower in target_lower:
            return 80

        # Simple word overlap calculation
        target_words = set(target_lower.split())
        candidate_words = set(candidate_lower.split())

        if not target_words or not candidate_words:
            return 0

        common_words = target_words.intersection(candidate_words)
        total_unique_words = target_words.union(candidate_words)

        if not total_unique_words:
            return 0

        word_match_ratio = len(common_words) / len(total_unique_words)
        base_score = int(word_match_ratio * 80)  # Max 80 for word matching

        # Bonus for length similarity
        length_diff = abs(len(target) - len(candidate))
        max_len = max(len(target), len(candidate))
        if max_len > 0:
            length_similarity = 1 - (length_diff / max_len)
            length_bonus = int(length_similarity * 10)  # Max 10 for length similarity
        else:
            length_bonus = 0

        # Bonus for brand/size detection (would be enhanced in real implementation)
        brand_size_bonus = 0
        # This would check for matching brand and size indicators

        total_score = min(100, base_score + length_bonus + brand_size_bonus)
        return total_score