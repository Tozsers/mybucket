"""
Minimal HTTP client fallback that mimics the subset of requests used by the app.

This allows the application to run in environments where the requests library
is not installed. It uses urllib under the hood.
"""

from __future__ import annotations

import urllib.error
import urllib.request
from typing import Dict, Optional


class Response:
    """Simple response wrapper with the attributes we need."""

    def __init__(self, body: bytes, status: int) -> None:
        self._body = body
        self.status_code = status

    @property
    def text(self) -> str:
        return self._body.decode("utf-8", errors="replace")

    def raise_for_status(self) -> None:
        if 400 <= self.status_code:
            raise RuntimeError(f"HTTP error: {self.status_code}")


class Session:
    """Minimal session with headers and get/post methods."""

    def __init__(self) -> None:
        self.headers: Dict[str, str] = {}

    def get(self, url: str, timeout: int = 10):
        request = urllib.request.Request(url, headers=self.headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return Response(response.read(), response.status)
        except urllib.error.HTTPError as exc:
            return Response(exc.read(), exc.code)

    def post(
        self,
        url: str,
        data: bytes,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 10,
    ):
        combined = dict(self.headers)
        if headers:
            combined.update(headers)
        request = urllib.request.Request(url, data=data, headers=combined, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return Response(response.read(), response.status)
        except urllib.error.HTTPError as exc:
            return Response(exc.read(), exc.code)


def post(
    url: str, data: bytes, headers: Optional[Dict[str, str]] = None, timeout: int = 10
):
    """Module-level post helper to match requests.post usage."""
    return Session().post(url, data=data, headers=headers, timeout=timeout)
