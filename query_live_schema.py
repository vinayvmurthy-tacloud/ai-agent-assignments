#!/usr/bin/env python
"""Query live Databricks workspace schema and columns using databricks-sdk."""

import logging
import os
from databricks.sdk import WorkspaceClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set up environment
host = os.getenv("DATABRICKS_HOST", "https://dbc-aa62b531-b8a5.cloud.databricks.com")
token = os.getenv("DATABRICKS_TOKEN", "dapi7d5cbc561456ee46c79c5e1145642a15")
genie_space_id = os.getenv("GENIE_SPACE_ID", "01f1ed1533f31f2cba387c2101fd7469")

logger.info(f"Connecting to Databricks at {host}")
logger.info(f"Genie Space ID: {genie_space_id}")

try:
    # Create workspace client
    client = WorkspaceClient(host=host, token=token)
    
    # Test connection
    logger.info("Testing connection...")
    user = client.current_user.me()
    logger.info(f"✓ Connected as: {user.user_name}")
    
    # List all catalogs
    logger.info("\n" + "="*60)
    logger.info("CATALOGS IN WORKSPACE")
    logger.info("="*60)
    
    catalogs = client.catalogs.list()
    catalog_list = list(catalogs)
    
    if not catalog_list:
        logger.info("No catalogs found.")
    else:
        for catalog in catalog_list:
            logger.info(f"\n📦 Catalog: {catalog.name}")
            
            # List schemas in this catalog
            try:
                schemas = client.schemas.list(catalog_name=catalog.name)
                schema_list = list(schemas)
                
                for schema in schema_list:
                    logger.info(f"  └─ Schema: {schema.name}")
                    
                    # List tables in this schema
                    try:
                        tables = client.tables.list(catalog_name=catalog.name, schema_name=schema.name)
                        table_list = list(tables)
                        
                        for table in table_list:
                            logger.info(f"      └─ Table: {table.name} (Type: {table.table_type})")
                            
                            # Get table columns
                            try:
                                table_detail = client.tables.get(
                                    full_name=f"{catalog.name}.{schema.name}.{table.name}"
                                )
                                
                                if table_detail.columns:
                                    logger.info(f"           Columns ({len(table_detail.columns)}):")
                                    for col in table_detail.columns:
                                        col_type = col.type_text if col.type_text else str(col.type_)
                                        nullable = "NULL" if col.nullable else "NOT NULL"
                                        logger.info(f"             - {col.name}: {col_type} ({nullable})")
                                        if col.comment:
                                            logger.info(f"               Comment: {col.comment}")
                            except Exception as e:
                                logger.error(f"Error getting table details: {e}")
                    
                    except Exception as e:
                        logger.error(f"Error listing tables in {catalog.name}.{schema.name}: {e}")
            
            except Exception as e:
                logger.error(f"Error listing schemas in {catalog.name}: {e}")
    
    logger.info("\n" + "="*60)
    logger.info("SCHEMA DISCOVERY COMPLETE")
    logger.info("="*60)

except Exception as exc:
    logger.error(f"Failed to connect or query Databricks: {exc}")
    raise ValueError(f"Databricks connection failed: {exc}")
