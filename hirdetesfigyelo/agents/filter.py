"""
Filter agent: applies keyword, price, and fuzzy matching filters.

The goal is to reduce noise before notifications are sent. The fuzzy match uses
Python's difflib to avoid extra dependencies while still offering a similarity
threshold.
"""

from __future__ import annotations

import difflib
import logging
from typing import Any, Dict, Iterable, List


class FilterAgent:
    """Filter listings based on configurable rules."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)

    def _matches_keywords(self, title: str, keywords: Iterable[str], threshold: float) -> bool:
        """Check title against keywords with optional fuzzy matching."""
        title_lower = title.lower()
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in title_lower:
                return True
            if threshold > 0:
                ratio = difflib.SequenceMatcher(None, title_lower, keyword_lower).ratio()
                if ratio >= threshold:
                    return True
        return False

    def apply(self, listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Return listings that pass keyword and price filters."""
        filters = self.config.get("filters", {})
        keywords = filters.get("keywords", [])
        min_price = filters.get("min_price")
        max_price = filters.get("max_price")
        threshold = float(filters.get("fuzzy_threshold", 0.0))

        filtered: List[Dict[str, Any]] = []
        for item in listings:
            title = item.get("title", "")
            price = item.get("price")

            if keywords and not self._matches_keywords(title, keywords, threshold):
                continue

            if isinstance(price, (int, float)):
                if min_price is not None and price < min_price:
                    continue
                if max_price is not None and price > max_price:
                    continue

            filtered.append(item)

        self.logger.info("Filtered down to %s items", len(filtered))
        return filtered
