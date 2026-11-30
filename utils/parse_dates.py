import csv
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

DEFAULT_DATE_COLUMN = "date"


def parse_iso_dates(input_path, date_column=DEFAULT_DATE_COLUMN):
    """Read one column of a CSV file and parse its values as ISO 8601 dates.

    Returns a list of ``datetime`` objects, one per row. Blank cells become
    ``None``; any value that is not a valid ISO date raises ``ValueError``.
    """
    try:
        with open(input_path, newline="", encoding="utf-8-sig") as input_file:
            reader = csv.DictReader(input_file)
            if not reader.fieldnames or date_column not in reader.fieldnames:
                raise KeyError(f"column '{date_column}' not found in header {reader.fieldnames}")

            parsed_dates = []
            for row_number, row in enumerate(reader, start=2):
                raw_value = (row.get(date_column) or "").strip()
                if not raw_value:
                    parsed_dates.append(None)
                    continue
                try:
                    parsed_dates.append(datetime.fromisoformat(raw_value))
                except ValueError as exc:
                    raise ValueError(f"row {row_number}: invalid ISO date '{raw_value}'") from exc
    except Exception as exc:
        logger.error("Failed to parse dates in %s: %s", input_path, exc)
        raise ValueError(
            f"Could not parse '{date_column}' column from CSV '{input_path}': {exc}"
        ) from exc

    logger.info("Parsed %d date values from %s", len(parsed_dates), input_path)
    return parsed_dates
