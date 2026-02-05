<!--
  English manual for the hardware listing monitor.
  Goal: step-by-step guide for setup, configuration, usage, and extension.
-->

# Hardware Listing Monitor – English Manual

<!-- Short overview of the system's purpose. -->
This manual explains how to run and configure the Hungarian hardware listing
monitor that watches multiple marketplaces and webshops.

## 1) Prerequisites
<!-- Describe the required environment. -->
- Python **3.11** is required.
- The `requests` and `beautifulsoup4` packages are recommended, but the system
  includes fallback logic for minimal environments.

## 2) Installation
<!-- Step-by-step installation instructions. -->
1. Enter the project directory:
   ```bash
   cd hirdetesfigyelo
   ```
2. (Recommended) Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 3) Configuration
<!-- Explain the config.yaml structure. -->
Settings are stored in `config.yaml`.

- **`interval_seconds`**: wait time between cycles (seconds).
- **`filters`**:
  - `keywords`: list of keywords to match.
  - `min_price` / `max_price`: price bounds (HUF).
  - `fuzzy_threshold`: similarity threshold between 0 and 1.
- **`ntfy.url`**: ntfy topic URL (e.g., `https://ntfy.sh/topic`).
- **`sites`**: per-site configuration entries.

## 4) Running the app
<!-- Describe GUI and headless modes. -->
- GUI mode (when a display is available):
  ```bash
  python main.py
  ```
- Headless mode (server/testing):
  ```bash
  python main.py --once
  ```

## 5) Notifications (ntfy)
<!-- Explain how ntfy is used. -->
Notifications are sent via HTTP POST to the configured `ntfy.url`.
If you leave it empty, no notifications are sent.

## 6) Adding a new site
<!-- Provide extension steps. -->
1. Create a new file under `sites/` (e.g., `newsite.py`).
2. Implement `scrape(settings, session, logger)`.
3. Add the site entry under `sites` in `config.yaml`.

## 7) Troubleshooting
<!-- Tips for common issues. -->
- Check logs (terminal output or GUI log area).
- Update CSS selectors if a site changes its HTML.
- Proxy/network restrictions can block HTTP requests.

## 8) Maintenance
<!-- General guidance for upkeep. -->
- Clear or archive `data/seen.json` if you want to re-notify old listings.
- Adjust keywords and price thresholds to fit your needs.
