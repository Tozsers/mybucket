"""
Hardverapró scraper.

This module fetches listings from Hardverapró and extracts titles, prices, and
links using configurable CSS selectors.
"""

from __future__ import annotations

from typing import Any, Dict, List

from bs4 import BeautifulSoup

from .utils import collect_by_selectors, extract_price, build_listing_id


DEFAULTS = {
    "base_url": "https://hardverapro.hu",
    "item_selector": ".media",  # Fallback container
    "title_selector": ".media-body a",
    "price_selector": ".price",
}


def _fallback_parse(soup: BeautifulSoup, base_url: str) -> List[Dict[str, Any]]:
    """Fallback parser when selectors do not match."""
    results: List[Dict[str, Any]] = []
    for link in soup.select("a[href]"):
        title = link.get_text(strip=True)
        if not title or len(title) < 5:
            continue
        price = extract_price(link.parent.get_text(" ", strip=True))
        url = link["href"]
        if not url.startswith("http"):
            url = base_url.rstrip("/") + "/" + url.lstrip("/")
        results.append(
            {
                "id": build_listing_id("hardverapro", title, url),
                "title": title,
                "price": price,
                "url": url,
            }
        )
    return results


def scrape(settings: Dict[str, Any], session, logger) -> List[Dict[str, Any]]:
    """Scrape Hardverapró listings based on settings and defaults."""
    url = settings.get("url")
    if not url:
        return []

    response = session.get(url, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    base_url = settings.get("base_url", DEFAULTS["base_url"])
    item_selector = settings.get("item_selector", DEFAULTS["item_selector"])
    title_selector = settings.get("title_selector", DEFAULTS["title_selector"])
    price_selector = settings.get("price_selector", DEFAULTS["price_selector"])

    listings = list(
        collect_by_selectors(
            soup, "hardverapro", base_url, item_selector, title_selector, price_selector
        )
    )
    if not listings:
        logger.info("Hardverapro: using fallback parser")
        listings = _fallback_parse(soup, base_url)
    return listings
