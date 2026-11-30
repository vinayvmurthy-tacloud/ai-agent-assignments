import csv
import logging

logger = logging.getLogger(__name__)

DEFAULT_EMAIL_COLUMN = "email"


def clean_customer_emails(input_path, output_path=None, email_column=DEFAULT_EMAIL_COLUMN):
    """Trim whitespace and lowercase the email column of a CSV file.

    Returns the cleaned rows as a list of dicts. If ``output_path`` is given,
    the cleaned rows are also written there as CSV.
    """
    try:
        with open(input_path, newline="", encoding="utf-8-sig") as input_file:
            reader = csv.DictReader(input_file)
            fieldnames = reader.fieldnames
            if not fieldnames or email_column not in fieldnames:
                raise KeyError(f"column '{email_column}' not found in header {fieldnames}")
            rows = list(reader)

        for row in rows:
            email = row.get(email_column)
            if email is not None:
                row[email_column] = email.strip().lower()

        if output_path is not None:
            with open(output_path, "w", newline="", encoding="utf-8") as output_file:
                writer = csv.DictWriter(output_file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
    except Exception as exc:
        logger.error("Failed to clean emails in %s: %s", input_path, exc)
        raise ValueError(
            f"Could not clean '{email_column}' column from CSV '{input_path}': {exc}"
        ) from exc

    logger.info("Cleaned %d email values from %s", len(rows), input_path)
    return rows
