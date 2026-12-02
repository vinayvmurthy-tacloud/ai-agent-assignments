#!/usr/bin/env python3
"""
Data quality check for workspace.record_testing_lab.payment_records table.

This script uses the Databricks SQL API to inspect individual records for:
1. Missing or empty account_id
2. amount_cad with values <= 0
3. Invalid status values (not in: pending, completed, failed, cancelled)
4. Invalid YYYY-MM-DD date format
"""

import logging
import re
import requests
import sys
import os
from typing import List, Dict, Tuple
from urllib.parse import urljoin

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Data quality rules
VALID_STATUSES = {'pending', 'completed', 'failed', 'cancelled'}
DATE_PATTERN = r'^\d{4}-\d{2}-\d{2}'
TABLE_NAME = "workspace.record_testing_lab.payment_records"


class DatabricksSQLClient:
    """Client for Databricks SQL API queries."""
    
    def __init__(self, host: str, token: str, warehouse_id: str):
        self.host = host
        self.token = token
        self.warehouse_id = warehouse_id
        self.endpoint = urljoin(host, "/api/2.0/sql/statements")
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def execute_query(self, sql_query: str, timeout: int = 30) -> Tuple[bool, List]:
        """Execute a SQL query and return results."""
        payload = {
            "statement": sql_query,
            "warehouse_id": self.warehouse_id,
            "wait_timeout": f"{timeout}s",
            "disposition": "INLINE"
        }
        
        try:
            response = requests.post(self.endpoint, json=payload, headers=self.headers, timeout=timeout + 5)
            result = response.json()
            
            if response.status_code == 401:
                raise ValueError("Unauthorized - invalid token")
            
            state = result.get("status", {}).get("state")
            if state == "FAILED":
                error_msg = result.get("status", {}).get("error", {}).get("message", "Unknown error")
                raise ValueError(f"Query failed: {error_msg}")
            
            if state != "SUCCEEDED":
                raise ValueError(f"Query state: {state}")
            
            data = result.get("result", {}).get("data_array", [])
            return True, data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            return False, []


def dq_check_payment_records() -> int:
    """
    Execute data quality checks on payment_records table.
    Returns 0 if all checks pass, 1 if issues found, 2 if error occurred.
    """
    
    # Get credentials from environment
    host = os.environ.get("DATABRICKS_HOST", "https://dbc-aa62b531-b8a5.cloud.databricks.com")
    token = os.environ.get("DATABRICKS_TOKEN")
    
    if not token:
        logger.error("DATABRICKS_TOKEN environment variable not set")
        return 2
    
    if not host:
        logger.error("DATABRICKS_HOST environment variable not set")
        return 2
    
    try:
        # Initialize client
        logger.info(f"Connecting to Databricks workspace...")
        
        # First, get default warehouse
        client = DatabricksSQLClient(host, token, "placeholder")
        success, warehouses_result = client.execute_query("SHOW WAREHOUSES")
        
        if not success or not warehouses_result:
            logger.error("Failed to get warehouses")
            return 2
        
        warehouse_id = warehouses_result[0][0] if warehouses_result else None
        if not warehouse_id:
            logger.error("No warehouses found")
            return 2
        
        logger.info(f"Using warehouse: {warehouse_id}")
        
        # Update client with real warehouse
        client.warehouse_id = warehouse_id
        
        # Query the payment records table
        logger.info(f"Querying table {TABLE_NAME}...")
        success, records_data = client.execute_query(f"SELECT * FROM {TABLE_NAME}")
        
        if not success:
            logger.error(f"Failed to query {TABLE_NAME}")
            return 2
        
        if not records_data:
            logger.warning(f"No records found in {TABLE_NAME}")
            return 0
        
        logger.info(f"Retrieved {len(records_data)} records")
        
        # Get column names by querying schema
        schema_query = f"DESCRIBE TABLE {TABLE_NAME}"
        success, schema_data = client.execute_query(schema_query)
        
        if not success or not schema_data:
            logger.error(f"Failed to get schema for {TABLE_NAME}")
            return 2
        
        # Extract column names from first position (column_name is typically at index 0)
        columns = [row[0] for row in schema_data if row]
        logger.info(f"Table columns: {columns}")
        
        # Perform data quality checks
        issues: List[str] = []
        
        for record_num, record_values in enumerate(records_data, 1):
            record_dict = dict(zip(columns, record_values)) if record_values else {}
            
            # Check 1: Missing or empty account_id
            account_id = record_dict.get('account_id')
            if account_id is None or str(account_id).strip() == '':
                issues.append(f"Record {record_num}: Missing or empty account_id")
            
            # Check 2: amount_cad must be > 0
            try:
                amount_cad = record_dict.get('amount_cad')
                amount = float(amount_cad) if amount_cad is not None else 0
                if amount <= 0:
                    issues.append(f"Record {record_num}: amount_cad is {amount} (must be > 0)")
            except (ValueError, TypeError):
                issues.append(f"Record {record_num}: amount_cad has invalid value: {record_dict.get('amount_cad')}")
            
            # Check 3: status must be valid
            status = str(record_dict.get('status', '')).lower().strip()
            if status and status not in VALID_STATUSES:
                issues.append(f"Record {record_num}: Invalid status '{status}' (valid: {VALID_STATUSES})")
            
            # Check 4: date must be YYYY-MM-DD format
            date_field = record_dict.get('date')
            if date_field:
                date_str = str(date_field).strip()
                if not re.match(DATE_PATTERN, date_str):
                    issues.append(f"Record {record_num}: Invalid date format '{date_str}' (expected YYYY-MM-DD)")
            
            # Print the record for reference
            print(f"\nRecord {record_num}:")
            for col, val in record_dict.items():
                print(f"  {col}: {val}")
        
        # Print summary
        print("\n" + "="*70)
        print("DATA QUALITY CHECK SUMMARY")
        print("="*70)
        print(f"Table: {TABLE_NAME}")
        print(f"Total records checked: {len(records_data)}")
        print(f"Total issues found: {len(issues)}")
        
        if issues:
            print("\nISSUES FOUND:")
            for issue in issues:
                print(f"  - {issue}")
            return 1
        else:
            print("\nNo data quality issues found!")
            return 0
        
    except Exception as exc:
        logger.error(f"Error during data quality check: {exc}")
        import traceback
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    exit_code = dq_check_payment_records()
    sys.exit(exit_code)
