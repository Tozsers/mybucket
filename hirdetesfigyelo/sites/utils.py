"""
Shared helpers for site scrapers.

These functions keep per-site scrapers focused on selectors and URLs while
centralizing normalization logic.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Dict, Iterable, Optional

from bs4 import BeautifulSoup


PRICE_RE = re.compile(r"(\d+[\s\u00a0]?)+")


def extract_price(text: str) -> Optional[int]:
    """Extract an integer price from arbitrary text."""
    match = PRICE_RE.search(text.replace(".", " "))
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group(0))
    if not digits:
        return None
    return int(digits)


def build_listing_id(site: str, title: str, url: str) -> str:
    """Create a stable ID for a listing using a hash of key fields."""
    raw = f"{site}:{title}:{url}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def collect_by_selectors(
    soup: BeautifulSoup,
    site: str,
    base_url: str,
    item_selector: str,
    title_selector: str,
    price_selector: str,
) -> Iterable[Dict[str, Any]]:
    """Yield normalized listings using CSS selectors."""
    for item in soup.select(item_selector):
        title_node = item.select_one(title_selector)
        price_node = item.select_one(price_selector)
        link = title_node.get("href") if title_node else None

        if not title_node or not link:
            continue

        title = title_node.get_text(strip=True)
        url = link if link.startswith("http") else base_url.rstrip("/") + "/" + link.lstrip("/")
        price_text = price_node.get_text(strip=True) if price_node else ""
        price = extract_price(price_text) if price_text else None

        yield {
            "id": build_listing_id(site, title, url),
            "title": title,
            "price": price,
            "url": url,
        }
