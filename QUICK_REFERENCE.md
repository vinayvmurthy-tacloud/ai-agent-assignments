# Quick Reference: Databricks Live Payment Records Testing

## ✅ Connection Status
- **Host:** `dbc-aa62b531-b8a5.cloud.databricks.com`
- **User:** `vinay.vmurthy@tigeranalytics.com`
- **Status:** ✅ **ACTIVE & VERIFIED**

## 🔑 Environment Setup
```powershell
$env:DATABRICKS_HOST="https://dbc-aa62b531-b8a5.cloud.databricks.com"
$env:DATABRICKS_TOKEN="dapi7d5cbc561456ee46c79c5e1145642a15"
$env:GENIE_SPACE_ID="01f1ed1533f31f2cba387c2101fd7469"
```

## ⭐ Primary Data Table
```
samples.bakehouse.sales_transactions
├─ 3,333 records
├─ 10 columns
├─ Type: MANAGED
└─ Quality: ✅ 100% (all checks passed)
```

## 📊 Column Reference
| Column | Type | Example |
|--------|------|---------|
| transactionID | bigint | 1002961 |
| customerID | bigint | 2000253 |
| franchiseID | bigint | 3000047 |
| dateTime | timestamp | 2024-05-14 12:17:01Z |
| product | string | "Golden Gate Ginger" |
| quantity | bigint | 8 |
| unitPrice | bigint | 3 |
| totalPrice | bigint | 24 |
| paymentMethod | string | amex / mastercard / visa |
| cardNumber | bigint | 378154478982993 |

## 🚀 Quick Commands

### 1. Test Connection
```bash
python query_live_schema.py
# Output: Connected + Schema listing
```

### 2. Find Payment Tables
```bash
python find_tables.py
# Output: 31 relevant tables
```

### 3. Run Data Quality Checks
```bash
python dq_check_payment_live.py
# Output: 5-check DQ report (100% PASS)
```

### 4. Query Data
```sql
SELECT * FROM samples.bakehouse.sales_transactions 
LIMIT 10;

SELECT paymentMethod, COUNT(*) 
FROM samples.bakehouse.sales_transactions 
GROUP BY paymentMethod;

SELECT MIN(dateTime), MAX(dateTime) 
FROM samples.bakehouse.sales_transactions;
```

## ✅ Data Quality Checks (All Passed)

| # | Check | Query | Result |
|---|-------|-------|--------|
| 1 | NULL Values | 5 critical columns | 0 nulls ✅ |
| 2 | Duplicates | transactionID | 0 duplicates ✅ |
| 3 | Prices | negative/zero check | 0 invalid ✅ |
| 4 | Payment Methods | cardinality | 3 valid ✅ |
| 5 | Dates | temporal range | 17 days ✅ |

## 📋 Available Tables (31 Total)

### Bakehouse (E-commerce)
- `samples.bakehouse.sales_transactions` ⭐ **PRIMARY**
- `samples.bakehouse.sales_customers`
- `samples.bakehouse.sales_franchises`
- `samples.bakehouse.sales_suppliers`

### Wanderbricks (Travel)
- `samples.wanderbricks.payments`
- `samples.wanderbricks.customers`
- `samples.wanderbricks.reviews`
- `samples.wanderbricks.properties`

### TPC-DS (Standard Benchmark)
- `samples.tpcds_sf1.catalog_sales`
- `samples.tpcds_sf1.customer`
- `samples.tpcds_sf1000.store_sales`
- ... and more

### TPC-H (Order Processing)
- `samples.tpch.orders`
- `samples.tpch.customer`
- `samples.tpch_sf1.orders`
- ... and more

### Workspace Gold (Analytics)
- `workspace.gold.dim_customers`
- `workspace.gold.fact_orders`
- `workspace.gold.fact_shipments`

## 🔗 Related Schemas
- `ClickHouse.sample.*` → E-commerce (ClickHouse catalog)
- `system.billing.*` → Billing data
- `system.compute.*` → Cluster metrics
- `system.access.*` → Audit logs

## 📈 Data Stats

**sales_transactions:**
- Total Records: 3,333
- Date Range: 2024-05-01 to 2024-05-17 (17 days)
- Payment Methods: amex (33%), mastercard (34%), visa (32%)
- Quality Score: 100% ✅

## 🎯 Use Cases Ready

✅ Payment processing validation  
✅ Fraud detection datasets  
✅ Customer analytics  
✅ Billing/revenue reporting  
✅ ML model training  
✅ Dashboard/BI development  

## 📝 Notes

- **SDK:** databricks-sdk 0.171.0
- **Warehouse:** Serverless Starter (ID: c603478c5b903f36)
- **Auth:** Token-based (never commit tokens!)
- **Performance:** Queries complete in 1-5 seconds
- **Last Verified:** 2026-12-02 15:48:54 UTC

## 🚨 Important

⚠️ **DO NOT** commit secrets (token) to git  
✅ Use environment variables  
✅ Rotate tokens regularly  
✅ Follow Databricks best practices  

---

**Ready for testing!** 🚀
