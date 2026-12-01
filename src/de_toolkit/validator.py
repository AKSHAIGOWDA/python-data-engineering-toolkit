"""Schema and record-level data validator."""

from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class RecordValidator:
    required_fields: List[str] = field(default_factory=list)
    numeric_ranges: Dict[str, Tuple[Optional[float], Optional[float]]] = field(default_factory=dict)
    regex_patterns: Dict[str, str] = field(default_factory=dict)

    def validate(self, record: Dict[str, Any]) -> List[str]:
        """Return list of validation errors; empty list means valid."""
        errors: List[str] = []
        for col in self.required_fields:
            val = record.get(col)
            if val is None or (isinstance(val, str) and not val.strip()):
                errors.append(f"Missing required field '{col}'")

        for col, (min_val, max_val) in self.numeric_ranges.items():
            if col in record and record[col] is not None:
                try:
                    num = float(record[col])
                except (TypeError, ValueError):
                    errors.append(f"Field '{col}' is not numeric")
                    continue
                if min_val is not None and num < min_val:
                    errors.append(f"Field '{col}'={num} < {min_val}")
                if max_val is not None and num > max_val:
                    errors.append(f"Field '{col}'={num} > {max_val}")

        for col, pattern in self.regex_patterns.items():
            if col in record and record[col] is not None:
                if not re.match(pattern, str(record[col])):
                    errors.append(f"Field '{col}' does not match '{pattern}'")

        return errors
