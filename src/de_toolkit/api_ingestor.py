"""Paginated REST API ingestor with retry and exponential backoff."""

import json
import time
from typing import Any, Callable, Dict, Iterator, List, Optional
import urllib.request


def _default_get_json(url: str) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


class PaginatedAPIIngestor:
    def __init__(
        self,
        base_url: str,
        fetcher: Callable[[str], Dict[str, Any]] = _default_get_json,
        max_retries: int = 3,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.fetcher = fetcher
        self.max_retries = max_retries
        self.sleep_fn = sleep_fn

    def _fetch_with_retry(self, url: str) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 2):
            try:
                return self.fetcher(url)
            except Exception as exc:
                last_err = exc
                if attempt <= self.max_retries:
                    self.sleep_fn(0.05 * (2 ** (attempt - 1)))
        raise RuntimeError(f"Failed fetching {url}: {last_err}")

    def iter_pages(self, items_key: str = "items", next_key: str = "next_page") -> Iterator[List[Dict[str, Any]]]:
        next_url: Optional[str] = self.base_url
        while next_url:
            payload = self._fetch_with_retry(next_url)
            yield payload.get(items_key, [])
            next_url = payload.get(next_key)
