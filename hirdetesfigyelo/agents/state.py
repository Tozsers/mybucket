"""
State agent: tracks already-seen listings in a JSON file.

This prevents duplicate notifications when the application restarts.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


class StateAgent:
    """Persist and query listing IDs to avoid duplicates."""

    def __init__(self, state_path: Path) -> None:
        self.state_path = state_path
        self.logger = logging.getLogger(self.__class__.__name__)
        self._state: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load state from disk, creating an empty file if missing."""
        if not self.state_path.exists():
            self.state_path.write_text("{}", encoding="utf-8")
            self._state = {}
            return

        try:
            self._state = json.loads(self.state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            self.logger.warning("State file corrupted, resetting: %s", self.state_path)
            self._state = {}

    def _save(self) -> None:
        """Persist state to disk."""
        self.state_path.write_text(
            json.dumps(self._state, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def is_new(self, listing_id: str) -> bool:
        """Return True if listing has not been seen before."""
        return listing_id not in self._state

    def mark_seen(self, listing_id: str) -> None:
        """Mark listing as seen and persist immediately."""
        self._state[listing_id] = {
            "seen_at": datetime.utcnow().isoformat(timespec="seconds")
        }
        self._save()
