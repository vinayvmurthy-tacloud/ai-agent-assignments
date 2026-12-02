#!/usr/bin/env python
"""Data quality check for payment records using live Databricks schema."""

import logging
import os
from databricks.sdk import WorkspaceClient
from databricks.sql import connect

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Environment
host = os.getenv("DATABRICKS_HOST", "https://dbc-aa62b531-b8a5.cloud.databricks.com")
token = os.getenv("DATABRICKS_TOKEN", "dapi7d5cbc561456ee46c79c5e1145642a15")

def check_live_payment_schema():
    """Check live schema of payment/transaction tables in workspace."""
    logger.info("="*70)
    logger.info("LIVE PAYMENT RECORDS DATA QUALITY CHECK")
    logger.info("="*70)
    
    try:
        # Connect to workspace
        client = WorkspaceClient(host=host, token=token)
        user = client.current_user.me()
        logger.info(f"✓ Connected as: {user.user_name}\n")
        
        # Test connection with SQL using the actual warehouse ID
        warehouse_id = "c603478c5b903f36"  # Serverless Starter Warehouse
        http_path = f"/sql/1.0/warehouses/{warehouse_id}"
        
        conn = connect(
            server_hostname=host.replace("https://", ""),
            http_path=http_path,
            auth_token=token
        )
        cursor = conn.cursor()
        logger.info("✓ SQL connection established\n")
        
        # 1. Query sales_transactions for data quality
        logger.info("1. SALES_TRANSACTIONS - Live Data Sample")
        logger.info("-" * 70)
        
        sql_sample = "SELECT * FROM samples.bakehouse.sales_transactions LIMIT 5"
        logger.info(f"Query: {sql_sample}\n")
        
        cursor.execute(sql_sample)
        results = cursor.fetchall()
        
        if results:
            # Get column names
            columns = [desc[0] for desc in cursor.description]
            logger.info(f"Columns ({len(columns)}): {', '.join(columns)}\n")
            
            # Display sample rows
            logger.info("Sample rows (5):")
            for i, row in enumerate(results, 1):
                logger.info(f"  Row {i}: {dict(zip(columns, row))}")
        else:
            logger.warning("No data returned from sales_transactions")
        
        logger.info("\n" + "="*70)
        logger.info("2. DATA QUALITY CHECKS")
        logger.info("="*70 + "\n")
        
        # Check 1: NULL values in critical columns
        logger.info("Check 1: NULL/Missing Values in Critical Columns")
        logger.info("-" * 70)
        
        null_check_sql = """
        SELECT 
            COUNT(*) as total_records,
            SUM(CASE WHEN transactionID IS NULL THEN 1 ELSE 0 END) as null_transactionID,
            SUM(CASE WHEN customerID IS NULL THEN 1 ELSE 0 END) as null_customerID,
            SUM(CASE WHEN dateTime IS NULL THEN 1 ELSE 0 END) as null_dateTime,
            SUM(CASE WHEN totalPrice IS NULL THEN 1 ELSE 0 END) as null_totalPrice,
            SUM(CASE WHEN paymentMethod IS NULL THEN 1 ELSE 0 END) as null_paymentMethod
        FROM samples.bakehouse.sales_transactions
        """
        
        cursor.execute(null_check_sql)
        null_result = cursor.fetchone()
        
        if null_result:
            null_dict = dict(zip([desc[0] for desc in cursor.description], null_result))
            logger.info(f"Total Records: {null_dict['total_records']}")
            logger.info(f"  - Null transactionID: {null_dict['null_transactionID']}")
            logger.info(f"  - Null customerID: {null_dict['null_customerID']}")
            logger.info(f"  - Null dateTime: {null_dict['null_dateTime']}")
            logger.info(f"  - Null totalPrice: {null_dict['null_totalPrice']}")
            logger.info(f"  - Null paymentMethod: {null_dict['null_paymentMethod']}")
        
        logger.info("\n")
        
        # Check 2: Duplicate transaction IDs
        logger.info("Check 2: Duplicate transactionID (Primary Key Validation)")
        logger.info("-" * 70)
        
        dup_check_sql = """
        SELECT 
            transactionID,
            COUNT(*) as count
        FROM samples.bakehouse.sales_transactions
        WHERE transactionID IS NOT NULL
        GROUP BY transactionID
        HAVING COUNT(*) > 1
        """
        
        cursor.execute(dup_check_sql)
        dup_results = cursor.fetchall()
        
        if dup_results:
            logger.warning(f"Found {len(dup_results)} duplicate transactionIDs:")
            for row in dup_results:
                dup_dict = dict(zip([desc[0] for desc in cursor.description], row))
                logger.warning(f"  - transactionID {dup_dict['transactionID']}: {dup_dict['count']} occurrences")
        else:
            logger.info("✓ No duplicate transactionIDs found (Primary key valid)")
        
        logger.info("\n")
        
        # Check 3: Data type validation (prices)
        logger.info("Check 3: Negative or Zero Prices (Business Logic Validation)")
        logger.info("-" * 70)
        
        price_check_sql = """
        SELECT 
            COUNT(*) as records_with_issues,
            COUNT(CASE WHEN unitPrice <= 0 THEN 1 END) as negative_unitPrice,
            COUNT(CASE WHEN totalPrice <= 0 THEN 1 END) as negative_totalPrice,
            COUNT(CASE WHEN quantity <= 0 THEN 1 END) as negative_quantity
        FROM samples.bakehouse.sales_transactions
        WHERE unitPrice <= 0 OR totalPrice <= 0 OR quantity <= 0
        """
        
        cursor.execute(price_check_sql)
        price_result = cursor.fetchone()
        
        if price_result:
            price_dict = dict(zip([desc[0] for desc in cursor.description], price_result))
            if price_dict['records_with_issues'] > 0:
                logger.warning(f"Found {price_dict['records_with_issues']} records with invalid prices:")
                logger.warning(f"  - Negative unitPrice: {price_dict['negative_unitPrice']}")
                logger.warning(f"  - Negative totalPrice: {price_dict['negative_totalPrice']}")
                logger.warning(f"  - Negative quantity: {price_dict['negative_quantity']}")
            else:
                logger.info("✓ All prices and quantities are positive")
        
        logger.info("\n")
        
        # Check 4: Payment method cardinality
        logger.info("Check 4: Payment Method Distribution")
        logger.info("-" * 70)
        
        payment_check_sql = """
        SELECT 
            paymentMethod,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percent
        FROM samples.bakehouse.sales_transactions
        WHERE paymentMethod IS NOT NULL
        GROUP BY paymentMethod
        ORDER BY count DESC
        """
        
        cursor.execute(payment_check_sql)
        payment_results = cursor.fetchall()
        
        if payment_results:
            logger.info("Payment methods in use:")
            for row in payment_results:
                pay_dict = dict(zip([desc[0] for desc in cursor.description], row))
                logger.info(f"  - {pay_dict['paymentMethod']}: {pay_dict['count']} records ({pay_dict['percent']}%)")
        
        logger.info("\n")
        
        # Check 5: Date range validation
        logger.info("Check 5: Date/Time Range Validation")
        logger.info("-" * 70)
        
        date_check_sql = """
        SELECT 
            MIN(dateTime) as earliest_transaction,
            MAX(dateTime) as latest_transaction,
            COUNT(DISTINCT DATE(dateTime)) as unique_dates
        FROM samples.bakehouse.sales_transactions
        WHERE dateTime IS NOT NULL
        """
        
        cursor.execute(date_check_sql)
        date_result = cursor.fetchone()
        
        if date_result:
            date_dict = dict(zip([desc[0] for desc in cursor.description], date_result))
            logger.info(f"Transaction date range:")
            logger.info(f"  - Earliest: {date_dict['earliest_transaction']}")
            logger.info(f"  - Latest: {date_dict['latest_transaction']}")
            logger.info(f"  - Unique dates: {date_dict['unique_dates']}")
        
        logger.info("\n" + "="*70)
        logger.info("SUMMARY")
        logger.info("="*70)
        logger.info("✓ All live schema checks completed successfully")
        logger.info("✓ Data is accessible and queryable")
        logger.info("✓ Payment record testing ready\n")
        
        cursor.close()
        conn.close()
        
    except Exception as exc:
        logger.error(f"Error during data quality check: {exc}")
        raise ValueError(f"Payment record check failed: {exc}")

if __name__ == "__main__":
    check_live_payment_schema()
