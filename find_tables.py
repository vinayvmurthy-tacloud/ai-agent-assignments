#!/usr/bin/env python
"""Find payment/transaction tables in Databricks workspace."""

import logging
import os
from databricks.sdk import WorkspaceClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

host = os.getenv("DATABRICKS_HOST", "https://dbc-aa62b531-b8a5.cloud.databricks.com")
token = os.getenv("DATABRICKS_TOKEN", "dapi7d5cbc561456ee46c79c5e1145642a15")

try:
    client = WorkspaceClient(host=host, token=token)
    user = client.current_user.me()
    logger.info(f"Connected as: {user.user_name}\n")
    
    # Find tables containing "payment", "sales", "transaction", "order"
    keywords = ["payment", "sales", "transaction", "order", "customer"]
    
    catalogs = client.catalogs.list()
    catalog_list = list(catalogs)
    
    logger.info("Searching for relevant tables...")
    logger.info("=" * 70 + "\n")
    
    found_tables = []
    
    for catalog in catalog_list:
        try:
            schemas = client.schemas.list(catalog_name=catalog.name)
            schema_list = list(schemas)
            
            for schema in schema_list:
                try:
                    tables = client.tables.list(catalog_name=catalog.name, schema_name=schema.name)
                    table_list = list(tables)
                    
                    for table in table_list:
                        # Check if table name contains our keywords
                        table_name_lower = table.name.lower()
                        for keyword in keywords:
                            if keyword in table_name_lower:
                                full_name = f"{catalog.name}.{schema.name}.{table.name}"
                                found_tables.append(full_name)
                                logger.info(f"✓ Found: {full_name}")
                                break
                
                except Exception as e:
                    pass  # Skip schemas with access issues
        
        except Exception as e:
            pass  # Skip catalogs with access issues
    
    logger.info("\n" + "=" * 70)
    logger.info(f"Total relevant tables found: {len(found_tables)}\n")
    
    if found_tables:
        logger.info("Tables ready for DQ checks:")
        for tbl in sorted(found_tables):
            logger.info(f"  - {tbl}")
    else:
        logger.warning("No relevant tables found!")

except Exception as exc:
    logger.error(f"Error: {exc}")
    raise
