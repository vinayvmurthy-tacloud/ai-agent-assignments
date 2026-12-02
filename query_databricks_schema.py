"""Query live Databricks schema for payment records tables."""
import logging
import os
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import GetMetastoreRequest

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Databricks workspace connection details
DATABRICKS_HOST = os.environ.get("DATABRICKS_HOST")
# Token should be set in DATABRICKS_TOKEN environment variable
DATABRICKS_TOKEN = os.environ.get("DATABRICKS_TOKEN")

if not DATABRICKS_HOST:
    raise ValueError(
        "DATABRICKS_HOST environment variable not set. "
        "Please set it with your workspace host URL."
    )

if not DATABRICKS_TOKEN:
    raise ValueError(
        "DATABRICKS_TOKEN environment variable not set. "
        "Please set it with your personal access token."
    )

try:
    # Initialize the Databricks client
    ws = WorkspaceClient(host=DATABRICKS_HOST, token=DATABRICKS_TOKEN)
    
    logger.info("Connected to Databricks workspace successfully")
    logger.info(f"Host: {DATABRICKS_HOST}")
    
    # Get current user info
    current_user = ws.current_user.me()
    logger.info(f"Current user: {current_user.display_name}")
    
    # List all catalogs
    logger.info("\n=== CATALOGS ===")
    catalogs = list(ws.catalogs.list())
    for catalog in catalogs:
        logger.info(f"Catalog: {catalog.name}")
        
        # List schemas in each catalog
        try:
            schemas = list(ws.schemas.list(catalog_name=catalog.name))
            for schema in schemas:
                logger.info(f"  Schema: {schema.name}")
                
                # List tables in each schema
                try:
                    tables = list(ws.tables.list(catalog_name=catalog.name, schema_name=schema.name))
                    for table in tables:
                        # Check if table name contains "payment"
                        if "payment" in table.name.lower():
                            logger.info(f"    *** TABLE (PAYMENT): {table.name} ***")
                            
                            # Get detailed table info
                            try:
                                table_info = ws.tables.get(
                                    full_name=f"{catalog.name}.{schema.name}.{table.name}"
                                )
                                
                                logger.info(f"      Columns:")
                                if table_info.columns:
                                    for col in table_info.columns:
                                        logger.info(
                                            f"        - {col.name}: {col.type_text} "
                                            f"(nullable={col.nullable}, comment={col.comment})"
                                        )
                                logger.info("")
                            except Exception as e:
                                logger.error(f"      Error getting table details: {e}")
                        else:
                            logger.info(f"    table: {table.name}")
                            
                except Exception as e:
                    logger.warning(f"  Error listing tables in {schema.name}: {e}")
                    
        except Exception as e:
            logger.warning(f"  Error listing schemas in {catalog.name}: {e}")
    
    logger.info("\n=== QUERY COMPLETE ===")
    
except Exception as exc:
    logger.error(f"Failed to connect to Databricks workspace: {exc}")
    raise
