# Python Data Engineering Toolkit

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)

A reusable Python utility library for common data engineering tasks: chunked file streaming, schema/row validation, paginated REST API ingestion with retries, database batch upserts, and structured JSON logging.

---

## Modules

- `de_toolkit.file_processor` — Memory-efficient chunked CSV and JSONL readers.
- `de_toolkit.validator` — Declarative record validation (required fields, ranges, regex patterns).
- `de_toolkit.api_ingestor` — Paginated API client with exponential-backoff retries.
- `de_toolkit.db_connector` — Context-managed database connector supporting batch upserts (SQLite built-in, SQLAlchemy-ready).
- `de_toolkit.logger` — Structured JSON formatter for observability pipelines.

---

## Folder Structure

```text
python-data-engineering-toolkit/
├── src/
│   └── de_toolkit/
│       ├── __init__.py
│       ├── api_ingestor.py
│       ├── db_connector.py
│       ├── file_processor.py
│       ├── logger.py
│       └── validator.py
├── tests/
│   └── test_toolkit.py
├── requirements.txt
└── README.md
```

---

## Testing

```bash
python -m unittest discover -s tests -v
```
