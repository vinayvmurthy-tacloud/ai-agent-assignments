# Databricks Live Connection Index

**Status:** ✅ **ALL CHECKS PASSED**  
**Date:** 2026-12-02 15:48:54 UTC  
**Connection:** ✅ Active & Verified  

---

## 📋 Documentation Files

### 1. **[DATABRICKS_LIVE_SUMMARY.md](./DATABRICKS_LIVE_SUMMARY.md)** ⭐ **START HERE**
- **Purpose:** Complete overview of connection, testing, and results
- **Length:** ~9 KB
- **Contains:** 
  - Connection verification details
  - Tools overview
  - Testing workflow
  - Key findings and recommendations
- **Read Time:** 10-15 minutes

### 2. **[QUICK_REFERENCE.md](./QUICK_REFERENCE.md)** 🚀 **QUICK START**
- **Purpose:** Fast reference for commands, tables, and checks
- **Length:** ~4 KB
- **Contains:**
  - Connection credentials
  - SQL query examples
  - Table list
  - Data quality results summary
- **Read Time:** 2-3 minutes

### 3. **[LIVE_DQ_CHECK_RESULTS.md](./LIVE_DQ_CHECK_RESULTS.md)** 📊 **RESULTS**
- **Purpose:** Detailed data quality check report
- **Length:** ~8.5 KB
- **Contains:**
  - Executive summary
  - Live data sample (5 real rows)
  - 6 detailed check results
  - Metrics and recommendations
- **Read Time:** 5-10 minutes

### 4. **[DATABRICKS_SCHEMA_REPORT.md](./DATABRICKS_SCHEMA_REPORT.md)** 📚 **SCHEMA**
- **Purpose:** Catalog/schema/table inventory
- **Length:** ~5.75 KB
- **Contains:**
  - Workspace structure
  - Key tables for testing
  - Column reference
  - Connection details
- **Read Time:** 5-10 minutes

---

## 🛠️ Script Files

### Discovery Tools

#### 1. **`query_live_schema.py`**
Enumerate entire workspace schema using WorkspaceClient

```bash
python query_live_schema.py
```

**Output:** 
- All catalogs, schemas, tables
- Column names, types, nullability
- Comments and descriptions
- ~290 KB detailed metadata

**When to use:** Full workspace audit, schema documentation

---

#### 2. **`find_tables.py`**
Find tables matching keywords: payment, sales, transaction, order, customer

```bash
python find_tables.py
```

**Output:**
- 31 relevant tables found
- Fully qualified names (`catalog.schema.table`)
- Useful for data discovery

**When to use:** Locating specific data domains quickly

---

#### 3. **`get_warehouse_id.py`**
Discover SQL warehouse IDs and status

```bash
python get_warehouse_id.py
```

**Output:**
- Available warehouses + IDs
- Warehouse state and details
- Required for SQL connections

**When to use:** Setting up SQL connections, troubleshooting

---

### Data Quality Tools

#### 4. **`dq_check_payment_live.py`** ⭐ **PRIMARY TOOL**
Execute 5 comprehensive data quality checks on live payment records

```bash
python dq_check_payment_live.py
```

**Checks performed:**
1. NULL/Missing values in critical columns
2. Duplicate primary key detection
3. Price/quantity validation (negative/zero)
4. Payment method cardinality
5. Date/time range consistency

**Output:**
```
✓ Connected as: vinay.vmurthy@tigeranalytics.com
✓ SQL connection established
✓ 5 Quality Checks Completed
✓ Data Quality Score: 100%
✓ All checks PASSED
```

**When to use:** Validating payment data before analytics/ML

---

## 🔑 Environment Setup

### Set Credentials

**Bash/Linux/Mac:**
```bash
export DATABRICKS_HOST="https://dbc-aa62b531-b8a5.cloud.databricks.com"
export DATABRICKS_TOKEN="dapi7d5cbc561456ee46c79c5e1145642a15"
export GENIE_SPACE_ID="01f1ed1533f31f2cba387c2101fd7469"
```

**PowerShell:**
```powershell
$env:DATABRICKS_HOST="https://dbc-aa62b531-b8a5.cloud.databricks.com"
$env:DATABRICKS_TOKEN="dapi7d5cbc561456ee46c79c5e1145642a15"
$env:GENIE_SPACE_ID="01f1ed1533f31f2cba387c2101fd7469"
```

**Windows CMD:**
```cmd
set DATABRICKS_HOST=https://dbc-aa62b531-b8a5.cloud.databricks.com
set DATABRICKS_TOKEN=dapi7d5cbc561456ee46c79c5e1145642a15
set GENIE_SPACE_ID=01f1ed1533f31f2cba387c2101fd7469
```

---

## ⭐ Primary Data Table

```
Catalog:  samples
Schema:   bakehouse
Table:    sales_transactions

Records:  3,333
Columns:  10
Type:     MANAGED
Quality:  ✅ 100% (all DQ checks passed)

Full Path: samples.bakehouse.sales_transactions
```

### Columns:
- `transactionID` (bigint) - Unique transaction ID
- `customerID` (bigint) - Customer reference
- `franchiseID` (bigint) - Franchise reference
- `dateTime` (timestamp) - Transaction timestamp
- `product` (string) - Product name
- `quantity` (bigint) - Item quantity
- `unitPrice` (bigint) - Price per unit
- `totalPrice` (bigint) - Total value
- `paymentMethod` (string) - amex/mastercard/visa
- `cardNumber` (bigint) - Card reference

---

## 📊 Data Quality Results

| Check | Result | Status |
|-------|--------|--------|
| NULL Values (5 columns) | 0 nulls / 3,333 records | ✅ PASS |
| Duplicate transactionID | 0 duplicates | ✅ PASS |
| Invalid Prices | 0 negative/zero | ✅ PASS |
| Payment Methods | 3 valid, balanced | ✅ PASS |
| Date Range | 2024-05-01 to 2024-05-17 | ✅ PASS |

**Overall Score:** 100% ✅

---

## 🎯 Recommended Reading Order

### For Quick Start (5 minutes):
1. Read: [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)
2. Run: `python dq_check_payment_live.py`
3. Done!

### For Full Understanding (30 minutes):
1. Read: [DATABRICKS_LIVE_SUMMARY.md](./DATABRICKS_LIVE_SUMMARY.md)
2. Read: [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)
3. Read: [LIVE_DQ_CHECK_RESULTS.md](./LIVE_DQ_CHECK_RESULTS.md)
4. Scan: [DATABRICKS_SCHEMA_REPORT.md](./DATABRICKS_SCHEMA_REPORT.md)

### For Production Setup (1 hour):
1. Read all documentation above
2. Run all discovery scripts
3. Run data quality checks
4. Set up environment variables
5. Plan data pipeline integration

---

## 🔗 Related Tables (Other Data Available)

### By Domain:

**Bakehouse (E-commerce) - 5 tables**
- sales_transactions ⭐
- sales_customers
- sales_franchises
- sales_suppliers
- media_customer_reviews

**Wanderbricks (Travel) - 10 tables**
- payments
- customers
- reviews
- properties
- users
- property_amenities
- ... and more

**TPC Standards (Benchmarks) - 16 tables**
- TPC-DS (catalog_sales, customer, etc.)
- TPC-H (orders, customer, etc.)
- Multiple scale factors (sf1, sf10, sf100, sf1000)

**Analytics (workspace.gold) - 3 tables**
- dim_customers
- fact_orders
- fact_shipments

**Total:** 31 relevant tables for testing

---

## 🚀 Usage Examples

### Example 1: Check Payment Data Quality
```bash
python dq_check_payment_live.py
```

### Example 2: Query Specific Payment Records
```python
from databricks.sql import connect

conn = connect(
    server_hostname="dbc-aa62b531-b8a5.cloud.databricks.com",
    http_path="/sql/1.0/warehouses/c603478c5b903f36",
    auth_token="dapi7d5cbc561456ee46c79c5e1145642a15"
)

cursor = conn.cursor()
cursor.execute("""
    SELECT * FROM samples.bakehouse.sales_transactions 
    WHERE paymentMethod = 'amex' 
    LIMIT 10
""")

for row in cursor.fetchall():
    print(row)
```

### Example 3: Join Payment with Customer
```sql
SELECT 
    t.transactionID,
    t.customerID,
    c.*, 
    t.totalPrice,
    t.paymentMethod
FROM samples.bakehouse.sales_transactions t
LEFT JOIN samples.bakehouse.sales_customers c 
    ON t.customerID = c.customerID
WHERE t.dateTime >= '2024-05-01'
LIMIT 100;
```

---

## ✅ Verification Checklist

Before using in production:

- [ ] Read [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)
- [ ] Set environment variables
- [ ] Run `python find_tables.py`
- [ ] Run `python dq_check_payment_live.py`
- [ ] Verify all checks pass
- [ ] Review sample data
- [ ] Check date range
- [ ] Confirm payment methods
- [ ] Ready for analytics!

---

## 🆘 Troubleshooting

### "Cannot connect"
1. Verify DATABRICKS_HOST and DATABRICKS_TOKEN are set
2. Run `python get_warehouse_id.py` to check connectivity
3. Check firewall/VPN

### "Table not found"
1. Use fully qualified name: `samples.bakehouse.sales_transactions`
2. Run `python find_tables.py` to find correct path
3. Verify catalog/schema existence

### "Warehouse error"
1. Run `python get_warehouse_id.py` to get correct warehouse ID
2. Check warehouse state (should not be STOPPED)
3. Verify HTTP path format

---

## 📞 Support

For issues or questions:
1. Check [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)
2. Review error message in script output
3. Run discovery tools to verify connection
4. Check Databricks documentation: https://docs.databricks.com

---

## 📄 Summary

✅ **Connected:** Databricks workspace verified  
✅ **Discovered:** 31 relevant tables found  
✅ **Validated:** 3,333 payment records checked  
✅ **Quality:** 100% data quality score  
✅ **Ready:** Production-ready payment data  

**Status:** ✅ **ALL SYSTEMS GO** 🚀

---

**Last Updated:** 2026-12-02 15:48:54 UTC  
**Documentation Version:** 1.0  
**All Files:** Generated & Verified
