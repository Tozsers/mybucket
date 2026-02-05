"""
UI agent: provides a Tkinter-based control panel for the monitoring loop.

If no display is available, the agent falls back to a headless runner to ensure
CLI/server environments still function.
"""

from __future__ import annotations

import logging
import queue
import threading
import time
from typing import Any, Dict, Optional


class UIAgent:
    """Wrap the monitoring loop with a GUI or headless runner."""

    def __init__(
        self,
        config: Dict[str, Any],
        collector,
        filter_agent,
        state_agent,
        notify_agent,
        headless: bool,
        run_once: bool,
    ) -> None:
        self.config = config
        self.collector = collector
        self.filter_agent = filter_agent
        self.state_agent = state_agent
        self.notify_agent = notify_agent
        self.headless = headless
        self.run_once = run_once
        self.logger = logging.getLogger(self.__class__.__name__)

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._log_queue: "queue.Queue[str]" = queue.Queue()

    def _log(self, message: str) -> None:
        """Log to both logger and UI queue."""
        self.logger.info(message)
        self._log_queue.put(message)

    def _run_cycle(self) -> None:
        """Run a single collection/filter/notify cycle."""
        listings = self.collector.collect()
        filtered = self.filter_agent.apply(listings)

        new_count = 0
        for item in filtered:
            listing_id = item.get("id")
            if not listing_id:
                continue
            if self.state_agent.is_new(listing_id):
                self.notify_agent.send(item)
                self.state_agent.mark_seen(listing_id)
                new_count += 1

        self._log(f"Cycle complete. New listings: {new_count}.")

    def _worker(self) -> None:
        """Background worker that runs until stopped."""
        interval = float(self.config.get("interval_seconds", 300))
        while not self._stop_event.is_set():
            self._run_cycle()
            if self.run_once:
                break
            self._stop_event.wait(interval)

    def _start_worker(self) -> None:
        """Start the background worker thread."""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def _stop_worker(self) -> None:
        """Stop the background worker thread."""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _run_headless(self) -> int:
        """Run in headless mode when GUI cannot be shown."""
        self._log("Headless mode active. Starting monitoring loop.")
        self._start_worker()
        if self._thread:
            self._thread.join()
        self._log("Headless run finished.")
        return 0

    def _run_gui(self) -> int:
        """Run the Tkinter GUI."""
        import tkinter as tk
        from tkinter import ttk

        root = tk.Tk()
        root.title("Hirdetésfigyelő - Hardware Monitor")

        root.geometry("700x500")

        main_frame = ttk.Frame(root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        config_frame = ttk.LabelFrame(main_frame, text="Beállítások", padding=10)
        config_frame.pack(fill=tk.X, pady=5)

        ttk.Label(config_frame, text="Kulcsszavak (vesszővel):").grid(
            row=0, column=0, sticky=tk.W
        )
        keywords_var = tk.StringVar(
            value=", ".join(self.config.get("filters", {}).get("keywords", []))
        )
        keywords_entry = ttk.Entry(config_frame, textvariable=keywords_var, width=60)
        keywords_entry.grid(row=0, column=1, sticky=tk.W)

        ttk.Label(config_frame, text="Max ár (Ft):").grid(row=1, column=0, sticky=tk.W)
        max_price_var = tk.StringVar(
            value=str(self.config.get("filters", {}).get("max_price", ""))
        )
        max_price_entry = ttk.Entry(config_frame, textvariable=max_price_var, width=20)
        max_price_entry.grid(row=1, column=1, sticky=tk.W)

        ttk.Label(config_frame, text="Ntfy URL:").grid(row=2, column=0, sticky=tk.W)
        ntfy_var = tk.StringVar(value=self.config.get("ntfy", {}).get("url", ""))
        ntfy_entry = ttk.Entry(config_frame, textvariable=ntfy_var, width=60)
        ntfy_entry.grid(row=2, column=1, sticky=tk.W)

        ttk.Label(config_frame, text="Intervallum (mp):").grid(
            row=3, column=0, sticky=tk.W
        )
        interval_var = tk.StringVar(value=str(self.config.get("interval_seconds", 300)))
        interval_entry = ttk.Entry(config_frame, textvariable=interval_var, width=20)
        interval_entry.grid(row=3, column=1, sticky=tk.W)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=5)

        start_button = ttk.Button(button_frame, text="Start")
        stop_button = ttk.Button(button_frame, text="Stop")
        start_button.pack(side=tk.LEFT, padx=5)
        stop_button.pack(side=tk.LEFT, padx=5)

        log_frame = ttk.LabelFrame(main_frame, text="Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)

        log_text = tk.Text(log_frame, height=15)
        log_text.pack(fill=tk.BOTH, expand=True)

        def _apply_settings() -> None:
            """Persist user edits back into the config dict."""
            keywords = [kw.strip() for kw in keywords_var.get().split(",") if kw.strip()]
            self.config.setdefault("filters", {})["keywords"] = keywords
            try:
                self.config.setdefault("filters", {})["max_price"] = int(
                    max_price_var.get()
                )
            except ValueError:
                self.config.setdefault("filters", {})["max_price"] = None
            self.config.setdefault("ntfy", {})["url"] = ntfy_var.get().strip()
            try:
                self.config["interval_seconds"] = int(interval_var.get())
            except ValueError:
                self.config["interval_seconds"] = 300

        def _start() -> None:
            _apply_settings()
            self._start_worker()
            self._log("Monitoring started.")

        def _stop() -> None:
            self._stop_worker()
            self._log("Monitoring stopped.")

        def _poll_logs() -> None:
            try:
                while True:
                    message = self._log_queue.get_nowait()
                    log_text.insert(tk.END, message + "\n")
                    log_text.see(tk.END)
            except queue.Empty:
                pass
            root.after(500, _poll_logs)

        start_button.configure(command=_start)
        stop_button.configure(command=_stop)

        _poll_logs()
        root.protocol("WM_DELETE_WINDOW", lambda: (self._stop_worker(), root.destroy()))
        root.mainloop()
        return 0

    def run(self) -> int:
        """Run the UI (GUI or headless)."""
        if self.headless:
            return self._run_headless()
        return self._run_gui()
