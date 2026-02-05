#!/usr/bin/env python3
"""
Main entry point for the Hungarian hardware listing monitor.

This file wires together the modular agents and starts the UI. The UI is
responsible for starting/stopping the background monitoring loop, while the
agents handle their respective responsibilities (collect/filter/state/notify).
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict


from agents.collector import CollectorAgent
from agents.filter import FilterAgent
from agents.notify import NotifyAgent
from agents.state import StateAgent
from agents.ui import UIAgent


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CONFIG_PATH = BASE_DIR / "config.yaml"


def _setup_logging() -> None:
    """Configure console logging for a clear, human-readable output."""
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
    )


def _parse_scalar(value: str) -> Any:
    """Parse a basic YAML scalar into Python types."""
    cleaned = value.strip().strip('"').strip("'")
    if cleaned.lower() in {"null", "none", "~", ""}:
        return None
    if cleaned.lower() in {"true", "false"}:
        return cleaned.lower() == "true"
    try:
        return int(cleaned)
    except ValueError:
        return cleaned


def _load_config() -> Dict[str, Any]:
    """Load a minimal YAML configuration without external dependencies."""
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Missing config.yaml at {CONFIG_PATH}. Please create it first."
        )

    lines = CONFIG_PATH.read_text(encoding="utf-8").splitlines()
    root: Dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(0, root)]

    def _next_significant_line(start: int) -> str | None:
        for idx in range(start, len(lines)):
            candidate = lines[idx].strip()
            if candidate and not candidate.startswith("#"):
                return candidate
        return None

    for index, raw in enumerate(lines):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(raw) - len(raw.lstrip())
        while stack and indent < stack[-1][0]:
            stack.pop()

        current = stack[-1][1]

        if stripped.startswith("- "):
            value = _parse_scalar(stripped[2:])
            if isinstance(current, list):
                current.append(value)
            continue

        if ":" in stripped:
            key, value_str = stripped.split(":", 1)
            key = key.strip()
            value_str = value_str.strip()

            if value_str == "":
                next_line = _next_significant_line(index + 1) or ""
                is_list = next_line.startswith("- ")
                new_container: Any = [] if is_list else {}
                if isinstance(current, dict):
                    current[key] = new_container
                stack.append((indent + 2, new_container))
            else:
                if isinstance(current, dict):
                    current[key] = _parse_scalar(value_str)

    return root


def _ensure_data_dir() -> None:
    """Create data directory if it doesn't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _build_agents(config: Dict[str, Any]) -> Dict[str, Any]:
    """Instantiate all agents with the shared configuration."""
    state_path = DATA_DIR / "seen.json"
    state_agent = StateAgent(state_path=state_path)
    collector_agent = CollectorAgent(config=config)
    filter_agent = FilterAgent(config=config)
    notify_agent = NotifyAgent(config=config)

    return {
        "state": state_agent,
        "collector": collector_agent,
        "filter": filter_agent,
        "notify": notify_agent,
    }


def main() -> int:
    """Application entry point with graceful error handling."""
    parser = argparse.ArgumentParser(description="Hardware listing monitor")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single collection cycle (useful for headless checks).",
    )
    args = parser.parse_args()

    _setup_logging()
    _ensure_data_dir()

    try:
        config = _load_config()
    except Exception as exc:  # noqa: BLE001 - we want a friendly message
        logging.getLogger("main").error("Failed to load config: %s", exc)
        return 1

    agents = _build_agents(config)

    # If we have no display, default to a headless run so the program still
    # functions in server environments. Users with a display get the GUI.
    headless = not os.environ.get("DISPLAY") and sys.platform != "win32"

    ui_agent = UIAgent(
        config=config,
        collector=agents["collector"],
        filter_agent=agents["filter"],
        state_agent=agents["state"],
        notify_agent=agents["notify"],
        headless=headless,
        run_once=args.once or headless,
    )

    return ui_agent.run()


if __name__ == "__main__":
    raise SystemExit(main())
