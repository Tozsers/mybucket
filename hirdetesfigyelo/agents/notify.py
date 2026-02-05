"""
Notify agent: sends ntfy notifications for new listings.

Uses a simple HTTP POST to the configured ntfy topic URL.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - fallback for minimal environments
    from agents import http_client as requests


class NotifyAgent:
    """Notify users via ntfy."""

    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)

    def send(self, listing: Dict[str, Any]) -> None:
        """Send a notification for a listing."""
        ntfy_url = self.config.get("ntfy", {}).get("url")
        if not ntfy_url:
            self.logger.warning("ntfy URL not configured, skipping notification")
            return

        title = f"{listing.get('site', 'Site')}: {listing.get('title', 'Listing')}"
        body = f"{listing.get('price', 'N/A')} Ft\n{listing.get('url', '')}"

        try:
            response = requests.post(
                ntfy_url,
                data=body.encode("utf-8"),
                headers={"Title": title},
                timeout=10,
            )
            response.raise_for_status()
            self.logger.info("Notification sent: %s", title)
        except Exception as exc:  # noqa: BLE001 - keep monitoring loop alive
            self.logger.warning("Notification failed: %s", exc)
