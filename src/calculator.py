def calculate_error_rate(failed_rows: int, total_rows: int) -> float:
    if total_rows == 0:
        return 0.0
    return (failed_rows / total_rows) * 100.0
