"""
Collector agent: aggregates results from all configured site scrapers.

This agent keeps site-specific logic separate (each site lives in its own file)
while providing a single normalized list of listings to the rest of the system.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any, Dict, List

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - fallback for minimal environments
    from agents import http_client as requests


class CollectorAgent:
    """Call each site scraper and normalize the output."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (X11; Linux x86_64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0 Safari/537.36"
                )
            }
        )

    def _load_scraper(self, module_name: str):
        """Import a scraper module dynamically based on its name."""
        return importlib.import_module(f"sites.{module_name}")

    def collect(self) -> List[Dict[str, Any]]:
        """Collect listings from every enabled site and normalize them."""
        listings: List[Dict[str, Any]] = []
        site_config = self.config.get("sites", {})

        for site_name, settings in site_config.items():
            if not settings.get("enabled", True):
                self.logger.info("Skipping %s (disabled)", site_name)
                continue

            try:
                scraper = self._load_scraper(site_name)
                site_listings = scraper.scrape(settings, self.session, self.logger)
                for item in site_listings:
                    item.setdefault("site", settings.get("label", site_name))
                listings.extend(site_listings)
                self.logger.info("%s: collected %s items", site_name, len(site_listings))
            except Exception as exc:  # noqa: BLE001 - keep system resilient
                self.logger.warning("%s: collector error: %s", site_name, exc)

        return listings
