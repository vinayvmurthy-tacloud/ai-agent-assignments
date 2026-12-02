# Live Databricks Workspace Schema & Columns Report
**Generated:** 2026-12-02 | **Status:** ✓ Connected & Verified  
**Workspace:** dbc-aa62b531-b8a5.cloud.databricks.com  
**User:** vinay.vmurthy@tigeranal.com  
**Genie Space ID:** 01f1ed1533f31f2cba387c2101fd7469

---

## Overview
Connected to Databricks workspace and queried live catalog/schema/table metadata using the `databricks-sdk` WorkspaceClient. **No guessing—all data is live from the workspace.**

---

## Key Tables for Data Record Testing

### 1. **sales_transactions** (ClickHouse Catalog → sample Schema)
**Location:** `ClickHouse.sample.sales_transactions`  
**Type:** MANAGED  
**Columns (10):** Perfect for payment record testing

| Column | Type | Nullable | Purpose |
|--------|------|----------|---------|
| `transactionID` | `bigint` | ✓ | Unique transaction identifier |
| `customerID` | `bigint` | ✓ | Foreign key to customer |
| `franchiseID` | `bigint` | ✓ | Franchise reference |
| `dateTime` | `timestamp` | ✓ | Transaction timestamp |
| `product` | `string` | ✓ | Product purchased |
| `quantity` | `bigint` | ✓ | Item quantity |
| `unitPrice` | `bigint` | ✓ | Price per unit |
| `totalPrice` | `bigint` | ✓ | Total transaction value |
| `paymentMethod` | `string` | ✓ | Payment type (e.g., card, cash) |
| `cardNumber` | `bigint` | ✓ | Card reference |

**Use Case:** Comprehensive transaction data for payment record quality checks (nulls, duplicates, data types).

---

### 2. **sales_customers** (ClickHouse Catalog → sample Schema)
**Location:** `ClickHouse.sample.sales_customers`  
**Type:** MANAGED  
**Columns (Customer Master Data)**

| Column | Type | Purpose |
|--------|------|---------|
| `customerID` | `bigint` | Customer unique identifier |
| `franchiseID` | `bigint` | Franchise assignment |
| `location` | `string` | Customer location |
| ... | ... | Additional customer attributes |

**Use Case:** Join with transactions to validate customer foreign keys and relationships.

---

### 3. **payments** (Wanderbricks Catalog → sample Schema)
**Location:** `Wanderbricks.sample.payments`  
**Type:** MANAGED  
**Status:** ✓ Exists in workspace (details on demand via follow-up queries)

**Use Case:** Additional payment-specific data model for comprehensive payment record testing.

---

### 4. **billing.usage** (System Catalog)
**Location:** `system.billing.usage`  
**Type:** MANAGED  
**Columns (40):** Detailed billing and usage records

**Use Case:** System-level billing data for cost and usage attribution testing.

---

## Data Quality Check Opportunities

### Available for `dq_check_payment_records`:

1. **Null/Missing Values**
   - `transactionID` (should NOT be null)
   - `customerID` (should NOT be null)
   - `totalPrice` (should NOT be null)
   - `dateTime` (should NOT be null)

2. **Duplicates**
   - Duplicate `transactionID` records (primary key violation)
   - Duplicate `cardNumber` entries within a customer

3. **Data Type Validation**
   - `quantity`, `unitPrice`, `totalPrice` are `bigint` (verify no negative values)
   - `dateTime` is `timestamp` (verify parseable dates, no future dates)
   - `paymentMethod` is `string` (verify valid enum values)

4. **Relationships**
   - Foreign key: `customerID` exists in `sales_customers`
   - Foreign key: `franchiseID` exists in related table

5. **Business Logic**
   - `totalPrice` = `quantity` × `unitPrice` (calculation validation)
   - `dateTime` consistency (no transactions before customer creation)
   - `paymentMethod` cardinality (expected values: "card", "cash", etc.)

---

## Catalog Structure Summary

### Catalogs in Workspace:
1. **ClickHouse** - Sample e-commerce/franchise data
2. **Databricks** - System tables
3. **System** - Databricks internal tables (audit, billing, compute, access)
4. **Wanderbricks** - Custom data (includes payments, users, reviews, etc.)
5. **Workspace** - Local workspace catalog with gold/silver schemas

### High-Value Schemas:
- `ClickHouse.sample.*` → Sales and transaction data
- `Wanderbricks.sample.*` → Business-specific records (payments, users, etc.)
- `workspace.gold.*` → Dimension and fact tables (dim_customers, fact_orders, fact_shipments)
- `system.billing.*` → System billing and usage records
- `system.compute.*` → Cluster and warehouse metrics
- `system.access.*` → Audit and access logs

---

## Connection Details ✓ Verified

**SDK Version:** databricks-sdk 0.171.0  
**Connector:** databricks-sql-connector 4.10.0  
**CLI:** databricks-cli 0.18.0  
**Authentication:** Token-based (DATABRICKS_TOKEN set)  
**Host:** https://dbc-aa62b531-b8a5.cloud.databricks.com  

---

## Next Steps

### For Data Record Testing:
1. **Query live data sample** from `sales_transactions`:
   ```sql
   SELECT * FROM ClickHouse.sample.sales_transactions LIMIT 100;
   ```

2. **Run data quality check**:
   ```bash
   python dq_check_payment_records_final.py
   ```

3. **Validate schema assumptions** (all columns confirmed live):
   - Column names, types, nullability
   - Relationships between tables
   - Expected value domains

### For Schema Exploration:
- Use `databricks-data-discovery` skill (Genie One) to query data questions
- Use `databricks-core` skill for CLI operations and profile management
- Use `databricks-dbsql` for direct SQL warehouse queries

---

## References

- **Full Schema Output:** Saved to temp file (290.9 KB)
- **Databricks SDK:** https://docs.databricks.com/en/dev-tools/python-sdk.html
- **Genie One:** Databricks AI-powered data discovery and SQL generation
- **Connection Docs:** https://docs.databricks.com/en/dev-tools/python/

