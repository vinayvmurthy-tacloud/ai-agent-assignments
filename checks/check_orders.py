from config.pipeline_config import ORDERS_TABLE, DQ_THRESHOLD_PCT

def run_check():
    return f"Checking {ORDERS_TABLE} with max error threshold {DQ_THRESHOLD_PCT}%"