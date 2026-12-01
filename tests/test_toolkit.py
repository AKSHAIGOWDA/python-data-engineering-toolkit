from pathlib import Path
import tempfile
import unittest

from src.de_toolkit import (
    DatabaseConnector,
    PaginatedAPIIngestor,
    RecordValidator,
    read_csv_chunks,
    read_jsonl,
)


class TestDataEngineeringToolkit(unittest.TestCase):
    def test_file_processors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_p = Path(tmp) / "sample.csv"
            csv_p.write_text("id,val\n1,a\n2,b\n3,c\n", encoding="utf-8")
            chunks = list(read_csv_chunks(str(csv_p), chunk_size=2))
            self.assertEqual([len(c) for c in chunks], [2, 1])

            jsonl_p = Path(tmp) / "sample.jsonl"
            jsonl_p.write_text('{"id": 1}\n{"id": 2}\n', encoding="utf-8")
            items = list(read_jsonl(str(jsonl_p)))
            self.assertEqual(len(items), 2)

    def test_validator(self) -> None:
        v = RecordValidator(
            required_fields=["id", "email"],
            numeric_ranges={"amount": (0.01, 10000.0)},
            regex_patterns={"email": r"^[^@]+@[^@]+\.[^@]+$"},
        )
        self.assertEqual(v.validate({"id": "1", "email": "a@b.com", "amount": 50}), [])
        errs = v.validate({"id": "", "email": "bad", "amount": -5})
        self.assertEqual(len(errs), 3)

    def test_paginated_api_ingestor_with_retry(self) -> None:
        calls = {"n": 0}

        def fake_fetch(url: str):
            calls["n"] += 1
            if calls["n"] == 1:
                raise ConnectionError("transient error")
            if url.endswith("/start"):
                return {"items": [{"id": 1}], "next_page": "https://api.test/page2"}
            return {"items": [{"id": 2}], "next_page": None}

        ingestor = PaginatedAPIIngestor("https://api.test/start", fetcher=fake_fetch, sleep_fn=lambda _: None)
        all_items = [item for page in ingestor.iter_pages() for item in page]
        self.assertEqual(all_items, [{"id": 1}, {"id": 2}])

    def test_db_connector_upsert(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with DatabaseConnector(str(Path(tmp) / "tk.db")) as db:
                count = db.upsert_batch("users", "id", [{"id": "1", "name": "Akshai"}])
                self.assertEqual(count, 1)
                rows = db.execute("SELECT name FROM users WHERE id = ?", ("1",))
                self.assertEqual(rows[0]["name"], "Akshai")


if __name__ == "__main__":
    unittest.main()
