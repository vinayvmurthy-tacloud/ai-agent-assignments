#!/usr/bin/env python3
"""
Data quality check using Databricks REST API directly.
Queries workspace.record_testing_lab.payment_records table.
"""

import json
import logging
import re
import requests
from urllib.parse import urljoin

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

VALID_STATUSES = {'pending', 'completed', 'failed', 'cancelled'}


def query_via_rest_api(sql_query: str, warehouse_id: str, token: str, host: str) -> list:
    """Execute SQL query via Databricks REST API."""
    endpoint = urljoin(host, "/api/2.0/sql/statements")
    
    payload = {
        "statement": sql_query,
        "warehouse_id": warehouse_id,
        "wait_timeout": "10s",
        "disposition": "INLINE"
    }
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    logger.info(f"Querying: {sql_query[:100]}...")
    response = requests.post(endpoint, json=payload, headers=headers, timeout=30)
    
    if response.status_code == 401:
        raise ValueError("Unauthorized - invalid token")
    elif response.status_code != 200:
        raise ValueError(f"API error ({response.status_code}): {response.text}")
    
    result = response.json()
    
    if "result" not in result:
        raise ValueError(f"Unexpected response: {result}")
    
    # Parse the results
    result_data = result.get("result", {})
    if "data_array" not in result_data:
        logger.warning("No data returned")
        return []
    
    return result_data["data_array"]


def get_warehouses(token: str, host: str) -> list:
    """Get list of SQL warehouses."""
    endpoint = urljoin(host, "/api/2.0/sql/warehouses")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(endpoint, headers=headers, timeout=10)
    
    if response.status_code == 401:
        raise ValueError("Unauthorized - invalid token")
    elif response.status_code != 200:
        raise ValueError(f"API error ({response.status_code}): {response.text}")
    
    result = response.json()
    return result.get("warehouses", [])


def dq_check_payment_records(token: str, host: str):
    """Execute data quality checks on payment_records table."""
    
    try:
        logger.info("Getting SQL warehouses...")
        warehouses = get_warehouses(token, host)
        
        if not warehouses:
            raise ValueError("No SQL warehouses found")
        
        # Use first warehouse
        warehouse_id = warehouses[0]["id"]
        logger.info(f"Using warehouse: {warehouse_id}")
        
        # Query the table
        sql_query = """
            SELECT 
                *
            FROM 
                workspace.record_testing_lab.payment_records
        """
        
        records_data = query_via_rest_api(sql_query, warehouse_id, token, host)
        
        logger.info(f"Total records: {len(records_data)}")
        
        # For REST API results, we need to know the column names
        # First, let's get the schema
        schema_query = "DESCRIBE TABLE workspace.record_testing_lab.payment_records"
        schema_data = query_via_rest_api(schema_query, warehouse_id, token, host)
        
        # Extract column names from schema
        columns = [row[0] for row in schema_data if row]
        logger.info(f"Table columns: {columns}")
        
        issues = []
        
        # Iterate through records
        for record_num, record_values in enumerate(records_data, 1):
            record_dict = dict(zip(columns, record_values)) if record_values else {}
            
            # Check 1: Missing account_id
            account_id = record_dict.get('account_id')
            if account_id is None or str(account_id).strip() == '':
                issues.append(f"Record {record_num}: Missing or empty account_id")
            
            # Check 2: amount_cad <= 0
            try:
                amount = float(record_dict.get('amount_cad', 0)) if record_dict.get('amount_cad') else 0
                if amount <= 0:
                    issues.append(f"Record {record_num}: amount_cad is {amount} (must be > 0)")
            except (ValueError, TypeError) as e:
                issues.append(f"Record {record_num}: amount_cad has invalid value: {record_dict.get('amount_cad')}")
            
            # Check 3: Invalid status
            status = str(record_dict.get('status', '')).lower().strip()
            if status and status not in VALID_STATUSES:
                issues.append(f"Record {record_num}: Invalid status '{status}' (valid: {VALID_STATUSES})")
            
            # Check 4: Invalid YYYY-MM-DD date format
            date_field = record_dict.get('date')
            if date_field:
                date_str = str(date_field).strip()
                if not re.match(r'^\d{4}-\d{2}-\d{2}', date_str):
                    issues.append(f"Record {record_num}: Invalid date format '{date_str}' (expected YYYY-MM-DD)")
            
            # Print the record
            print(f"\nRecord {record_num}:")
            for col, val in record_dict.items():
                print(f"  {col}: {val}")
        
        # Print summary
        print("\n" + "="*60)
        print("DATA QUALITY CHECK SUMMARY")
        print("="*60)
        print(f"Total records checked: {len(records_data)}")
        print(f"Total issues found: {len(issues)}")
        
        if issues:
            print("\nISSUES FOUND:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("\nNo data quality issues found!")
        
        return issues
        
    except Exception as exc:
        logger.error(f"Error during data quality check: {exc}")
        raise


if __name__ == "__main__":
    import sys
    import os
    
    # Try to get token from environment
    token = os.environ.get("DATABRICKS_TOKEN")
    host = os.environ.get("DATABRICKS_HOST")
    
    if not token:
        logger.error("DATABRICKS_TOKEN environment variable not set")
        logger.error("Please set DATABRICKS_TOKEN before running this script")
        sys.exit(1)
    
    if not host:
        logger.error("DATABRICKS_HOST environment variable not set")
        logger.error("Please set DATABRICKS_HOST before running this script")
        sys.exit(1)
    
    try:
        issues = dq_check_payment_records(token, host)
        if issues:
            print(f"\n❌ Found {len(issues)} data quality issues")
            sys.exit(1)
        else:
            print("\n✅ All data quality checks passed")
            sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
