#!/usr/bin/env python3
"""
Data quality check for workspace.record_testing_lab.payment_records table.
Checks for:
- Missing account_id
- amount_cad <= 0
- Invalid status
- Invalid YYYY-MM-DD date format
"""

import logging
import re
from databricks.sdk import WorkspaceClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Valid status values
VALID_STATUSES = {'pending', 'completed', 'failed', 'cancelled'}


def dq_check_payment_records():
    """Execute data quality checks on payment_records table."""
    
    try:
        # Create workspace client using default profile
        ws = WorkspaceClient()
        
        # Execute SQL to fetch all records from the table
        logger.info("Connecting to Databricks and querying payment_records table...")
        
        # Get the default warehouse
        warehouses = list(ws.warehouses.list())
        warehouse_id = None
        
        # Find a running warehouse
        for wh in warehouses:
            if hasattr(wh, 'state') and str(wh.state).lower() == 'running':
                warehouse_id = wh.id
                logger.info(f"Using running warehouse: {warehouse_id}")
                break
        
        # If no running warehouse, use the first one
        if not warehouse_id and warehouses:
            warehouse_id = warehouses[0].id
            logger.info(f"Using first available warehouse: {warehouse_id}")
        
        if not warehouse_id:
            raise ValueError("No SQL warehouse found")
        
        # Import sql connector after we know it's installed
        from databricks.sql import connect
        
        # Query the table using SQL connector
        logger.info(f"Querying table using warehouse {warehouse_id}...")
        
        # Get host from environment
        host = os.getenv("DATABRICKS_HOST")
        if not host:
            raise ValueError("DATABRICKS_HOST environment variable not set")
        
        with connect(
            host=host,
            warehouse_id=warehouse_id,
        ) as conn:
            cursor = conn.cursor()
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
                    # Check if it matches YYYY-MM-DD format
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
        raise ValueError(f"Failed to query payment_records table: {exc}")


if __name__ == "__main__":
    issues = dq_check_payment_records()
    if issues:
        print(f"\n❌ Found {len(issues)} data quality issues")
        exit(1)
    else:
        print("\n✅ All data quality checks passed")
        exit(0)
