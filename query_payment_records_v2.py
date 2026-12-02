#!/usr/bin/env python3
"""
Data quality check for workspace.record_testing_lab.payment_records table.
Uses Databricks SQL connector with token from CLI config.
"""

import logging
import os
import re
import json
import subprocess
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

VALID_STATUSES = {'pending', 'completed', 'failed', 'cancelled'}


def get_databricks_token():
    """Get Databricks token from CLI configuration."""
    try:
        # Try to get auth config from the databricks CLI
        import os
        from databricks.cli.configure.provider import get_config
        
        config = get_config()
        if config and config.token:
            logger.info("Got token from databricks-cli config")
            return config.token
        elif config and config.username:
            logger.info(f"Got credentials for user: {config.username}")
            # Try to get password
            return config.password
    except Exception as e:
        logger.warning(f"Could not get token from CLI config: {e}")
    
    return None


def dq_check_payment_records():
    """Execute data quality checks on payment_records table."""
    
    try:
        from databricks.sdk import WorkspaceClient
        from databricks.sql import connect
        
        logger.info("Creating Databricks WorkspaceClient...")
        
        # Try with explicit token if available
        token = get_databricks_token()
        
        if token:
            host = os.environ.get("DATABRICKS_HOST")
            if not host:
                raise ValueError("DATABRICKS_HOST environment variable not set")
            
            ws = WorkspaceClient(
                host=host,
                token=token
            )
        else:
            # Try default profile
            ws = WorkspaceClient()
        
        # Get the default warehouse
        logger.info("Listing warehouses...")
        warehouses = list(ws.warehouses.list())
        logger.info(f"Found {len(warehouses)} warehouses")
        
        warehouse_id = None
        for wh in warehouses:
            logger.info(f"Warehouse: {wh.id}, State: {wh.state}")
            if warehouse_id is None:
                warehouse_id = wh.id
                break
        
        if not warehouse_id:
            raise ValueError("No SQL warehouse found")
        
        logger.info(f"Using warehouse: {warehouse_id}")
        
        # Query the table using SQL connector
        logger.info(f"Connecting to Databricks SQL endpoint...")
        
        if token:
            host = os.environ.get("DATABRICKS_HOST")
            if not host:
                raise ValueError("DATABRICKS_HOST environment variable not set")
            
            conn = connect(
                host=host,
                http_path=f"/sql/1.0/warehouses/{warehouse_id}",
                auth_type="pat",
                token=token,
            )
        else:
            conn = connect(
                warehouse_id=warehouse_id
            )
        
        with conn:
            cursor = conn.cursor()
            logger.info("Executing query...")
            cursor.execute("""
                SELECT 
                    *
                FROM 
                    workspace.record_testing_lab.payment_records
            """)
            
            columns = [desc[0] for desc in cursor.description]
            logger.info(f"Table columns: {columns}")
            
            records = cursor.fetchall()
            logger.info(f"Total records: {len(records)}")
            
            issues = []
            
            # Iterate through records and check for data quality issues
            for idx, record in enumerate(records):
                record_dict = dict(zip(columns, record))
                record_num = idx + 1
                
                # Check 1: Missing account_id
                if record_dict.get('account_id') is None or str(record_dict.get('account_id')).strip() == '':
                    issues.append(f"Record {record_num}: Missing or empty account_id")
                
                # Check 2: amount_cad <= 0
                try:
                    amount = float(record_dict.get('amount_cad', 0))
                    if amount <= 0:
                        issues.append(f"Record {record_num}: amount_cad is {amount} (must be > 0)")
                except (ValueError, TypeError):
                    issues.append(f"Record {record_num}: amount_cad has invalid value: {record_dict.get('amount_cad')}")
                
                # Check 3: Invalid status
                status = str(record_dict.get('status', '')).lower().strip()
                if status not in VALID_STATUSES:
                    issues.append(f"Record {record_num}: Invalid status '{status}' (valid: {VALID_STATUSES})")
                
                # Check 4: Invalid YYYY-MM-DD date format
                date_field = record_dict.get('date')
                if date_field:
                    date_str = str(date_field).strip()
                    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                        issues.append(f"Record {record_num}: Invalid date format '{date_str}' (expected YYYY-MM-DD)")
                
                # Print the record for reference
                print(f"\nRecord {record_num}:")
                for col, val in record_dict.items():
                    print(f"  {col}: {val}")
            
            # Print summary
            print("\n" + "="*60)
            print("DATA QUALITY CHECK SUMMARY")
            print("="*60)
            print(f"Total records checked: {len(records)}")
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
        import traceback
        traceback.print_exc()
        raise ValueError(f"Failed to query payment_records table: {exc}")


if __name__ == "__main__":
    try:
        issues = dq_check_payment_records()
        if issues:
            print(f"\n❌ Found {len(issues)} data quality issues")
            sys.exit(1)
        else:
            print("\n✅ All data quality checks passed")
            sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
