from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import re
import logging

logger = logging.getLogger(__name__)

@dataclass
class ProductMatch:
    """Represents a matched product from a specific supplier"""
    supplier_name: str
    product_name: str
    brand: str
    size: str
    price: str
    availability: str
    url: str
    confidence_score: int
    match_reason: str

class ProductMatcher:
    """Service for matching products across suppliers"""

    @staticmethod
    def normalize_product_name(name: str) -> str:
        """Normalize product name for comparison"""
        if not name:
            return ""

        # Convert to lowercase and strip whitespace
        normalized = name.lower().strip()

        # Remove extra spaces
        normalized = re.sub(r'\s+', ' ', normalized)

        # Remove common punctuation that doesn't affect matching
        normalized = re.sub(r'[.,\-/]', ' ', normalized)

        # Remove extra spaces again
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        return normalized

    @staticmethod
    def extract_brand_and_size(product_name: str) -> tuple[str, str]:
        """Extract brand and size from product name"""
        # Common liquor brands
        common_brands = [
            "tito's", "titos", "grey goose", "belvedere", "ketel one",
            "stolichnaya", "absolut", "smirnoff", "captain morgan",
            "bacardi", "jack daniels", "jameson", "johnnie walker",
            "chivas regal", "glenfiddich", "macallan", "patron",
            "don julio", "jose cuervo", "bombay sapphire", "tanqueray",
            "hendricks", "ciroc", "effem"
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
            r'(\d+\.?\d*\s*litre)',
            r'(\d+\d+\.?\d*\s*liter)',
        ]

        product_lower = product_name.lower()
        brand_found = "Unknown"
        size_found = "Unknown"

        # Extract brand
        for brand in common_brands:
            if brand in product_lower:
                brand_found = brand.title()  # Restore original casing
                # Special cases
                if brand_found.lower() == "tito's":
                    brand_found = "Tito's"
                elif brand_found.lower() == "jack daniels":
                    brand_found = "Jack Daniel's"
                break

        # Extract size
        for pattern in size_patterns:
            match = re.search(pattern, product_name, re.IGNORECASE)
            if match:
                size_found = match.group(1)
                # Standardize format
                if "ml" in size_found.lower():
                    size_found = size_found.lower().replace("ml", "ml").strip()
                elif "l" in size_found.lower() and "ltr" not in size_found.lower():
                    size_found = size_found.lower().replace("l", "L").strip()
                break

        return brand_found, size_found

    @staticmethod
    def calculate_match_score(target: str, candidate: str) -> int:
        """Calculate similarity score between target and candidate product names"""
        if not target or not candidate:
            return 0

        target_norm = ProductMatcher.normalize_product_name(target)
        candidate_norm = ProductMatcher.normalize_product_name(candidate)

        # Exact match
        if target_norm == candidate_norm:
            return 100

        # Contains check
        if target_norm in candidate_norm:
            return 90
        if candidate_norm in target_norm:
            return 85

        # Word overlap
        target_words = set(target_norm.split())
        candidate_words = set(candidate_norm.split())

        if not target_words or not candidate_words:
            return 0

        intersection = target_words.intersection(candidate_words)
        union = target_words.union(candidate_words)

        if not union:
            return 0

        jaccard_similarity = len(intersection) / len(union)
        base_score = int(jaccard_similarity * 85)  # Max 85 for word matching

        # Length similarity bonus
        len_diff = abs(len(target_norm) - len(candidate_norm))
        max_len = max(len(target_norm), len(candidate_norm))
        if max_len > 0:
            length_similarity = 1 - (len_diff / max_len)
            length_bonus = int(length_similarity * 10)  # Max 10 for length
        else:
            length_bonus = 0

        # Brand/size matching bonus
        brand_size_bonus = 0
        try:
            target_brand, target_size = ProductMatcher.extract_brand_and_size(target)
            candidate_brand, candidate_size = ProductMatcher.extract_brand_and_size(candidate)

            if target_brand.lower() == candidate_brand.lower() and target_brand.lower() != "unknown":
                brand_size_bonus += 5
            if target_size.lower() == candidate_size.lower() and target_size.lower() != "unknown":
                brand_size_bonus += 5
        except:
            pass  # If extraction fails, no bonus

        total_score = min(100, base_score + length_bonus + brand_size_bonus)
        return max(0, total_score)

    @classmethod
    def find_best_matches(cls, target_product: str,
                         supplier_results: dict[str, list[dict]]) -> dict[str, list[ProductMatch]]:
        """
        Find the best product matches across all suppliers

        Args:
            target_product: The product name we're searching for
            supplier_results: Dict of supplier_name -> list of product dicts from search

        Returns:
            Dict of supplier_name -> list of ProductMatch objects sorted by confidence
        """
        results = {}

        for supplier_name, products in supplier_results.items():
            matches = []

            for product in products:
                product_name = product.get("name", "")
                if not product_name:
                    continue

                # Calculate match score
                score = cls.calculate_match_score(target_product, product_name)

                # Extract brand and size
                brand, size = cls.extract_brand_and_size(product_name)

                # Determine match reason
                match_reasons = []
                target_norm = cls.normalize_product_name(target_product)
                product_norm = cls.normalize_product_name(product_name)

                if target_norm == product_norm:
                    match_reasons.append("Exact match")
                elif target_norm in product_norm:
                    match_reasons.append("Contains target")
                elif product_norm in target_norm:
                    match_reasons.append("Target contains")

                target_brand, target_size = cls.extract_brand_and_size(target_product)
                if brand.lower() == target_brand.lower() and target_brand.lower() != "unknown":
                    match_reasons.append("Brand match")
                if size.lower() == target_size.lower() and target_size.lower() != "unknown":
                    match_reasons.append("Size match")

                match_reason = ", ".join(match_reasons) if match_reasons else "Partial match"

                match = ProductMatch(
                    supplier_name=supplier_name,
                    product_name=product_name,
                    brand=brand,
                    size=size,
                    price=product.get("price", ""),
                    availability=product.get("availability", ""),
                    url=product.get("url", ""),
                    confidence_score=score,
                    match_reason=match_reason
                )
                matches.append(match)

            # Sort by confidence score (descending)
            matches.sort(key=lambda x: x.confidence_score, reverse=True)
            results[supplier_name] = matches

        return results

    @classmethod
    def get_best_overall_match(cls, target_product: str,
                              supplier_results: dict[str, list[dict]]) -> Optional[ProductMatch]:
        """
        Get the single best match across all suppliers

        Returns:
            ProductMatch object or None if no good matches found
        """
        all_matches = cls.find_best_matches(target_product, supplier_results)

        # Flatten all matches
        flat_matches = []
        for supplier_matches in all_matches.values():
            flat_matches.extend(supplier_matches)

        if not flat_matches:
            return None

        # Return the match with highest confidence score
        return max(flat_matches, key=lambda x: x.confidence_score)