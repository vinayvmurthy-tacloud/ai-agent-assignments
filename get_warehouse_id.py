#!/usr/bin/env python
"""Get warehouse ID from Databricks workspace."""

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
    
    # List warehouses
    logger.info("Available SQL Warehouses:")
    logger.info("=" * 70)
    
    warehouses = client.warehouses.list()
    warehouse_list = list(warehouses)
    
    if warehouse_list:
        for wh in warehouse_list:
            logger.info(f"ID: {wh.id}")
            logger.info(f"  Name: {wh.name}")
            logger.info(f"  State: {wh.state}")
            logger.info(f"  Size: {wh.size}")
            logger.info("")
    else:
        logger.warning("No warehouses found!")
    
    # Also check endpoints
    logger.info("\nAvailable Endpoints:")
    logger.info("=" * 70)
    
    try:
        endpoints = client.query_endpoints.list()
        endpoint_list = list(endpoints)
        
        if endpoint_list:
            for ep in endpoint_list:
                logger.info(f"ID: {ep.id}")
                logger.info(f"  Name: {ep.name}")
                logger.info(f"  State: {ep.state}")
                logger.info("")
        else:
            logger.warning("No endpoints found!")
    except Exception as e:
        logger.info(f"Could not list endpoints: {e}")

except Exception as exc:
    logger.error(f"Error: {exc}")
    raise
