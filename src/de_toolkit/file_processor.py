"""Memory-efficient CSV and JSONL file processors."""

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterator, List


def read_csv_chunks(file_path: str, chunk_size: int = 500) -> Iterator[List[Dict[str, str]]]:
    """Yield lists of CSV rows up to chunk_size records at a time."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {file_path}")

    chunk: List[Dict[str, str]] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            chunk.append(row)
            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []
    if chunk:
        yield chunk


def read_jsonl(file_path: str) -> Iterator[Dict[str, Any]]:
    """Stream JSON Lines records one object at a time."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"JSONL not found: {file_path}")
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                yield json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no}: {exc}") from exc
