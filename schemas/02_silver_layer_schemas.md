# Silver Layer Table Schemas

## Overview
The Silver layer applies data cleansing, standardization, and column selection to Bronze layer data. It maintains a one-to-one relationship with source tables but with improved quality and structure.

---

## Assumptions

1. **Data Cleansing**:
   - Remove system/technical columns not needed for business analysis
   - Standardize null handling and data types
   - Convert timestamps to proper datetime format
   
2. **Column Selection**:
   - Keep only business-relevant columns (reduce from 267/287/145/173 to essential subset)
   - Preserve keys for joins and relationships
   
3. **Naming Convention**:
   - Use snake_case for consistency
   - Clear, descriptive column names
   
4. **Audit Columns**:
   - Preserve source system timestamps
   - Add Silver layer processing metadata
   
5. **Data Types**:
   - DECIMAL(18,2) for monetary amounts
   - DATE for date columns
   - TIMESTAMP for datetime columns
   - STRING for IDs and codes

---

## 1. silver_online_sales_header

Cleaned online sales order header information from SalesTable.

### Schema

| Column Name | Data Type | Description | Source Column | Nullable |
|-------------|-----------|-------------|---------------|----------|
| sales_order_id | STRING | Primary key - Sales order number | salesid | No |
| record_id | STRING | Unique record identifier | Id | No |
| customer_account | STRING | Customer account number | custaccount | Yes |
| invoice_account | STRING | Invoice account number | invoiceaccount | Yes |
| order_date | DATE | Order creation date | Extracted from createdon | Yes |
| delivery_date | DATE | Requested delivery date | deliverydate | Yes |
| currency_code | STRING | Transaction currency | currencycode | Yes |
| sales_pool_id | STRING | Sales pool identifier | salespoolid | Yes |
| sales_group | STRING | Sales group identifier | salesgroup | Yes |
| sales_status | INT | Order status code | salesstatus | Yes |
| sales_type | INT | Type of sale | salestype | Yes |
| channel_type | STRING | Sales channel (hardcoded 'ONLINE') | Derived | No |
| created_on | TIMESTAMP | Record creation timestamp | createdon | Yes |
| modified_on | TIMESTAMP | Record modification timestamp | modifiedon | Yes |
| source_modified_on | TIMESTAMP | Source system modification time | SinkModifiedOn | No |
| silver_processed_on | TIMESTAMP | Silver layer processing timestamp | System generated | No |

### Partitioning Strategy
- Partition by: `order_date` (monthly partitions)
- Z-Order by: `sales_order_id`, `customer_account`

### Key Transformations
- Convert date strings to DATE type
- Filter out test/cancelled orders if status indicates
- Standardize null representations
- Add channel_type = 'ONLINE' for unified channel reporting

---

## 2. silver_online_sales_line

Cleaned online sales order line items from SalesLine.

### Schema

| Column Name | Data Type | Description | Source Column | Nullable |
|-------------|-----------|-------------|---------------|----------|
| line_id | STRING | Primary key - Line record ID | Id | No |
| sales_order_id | STRING | Foreign key to header | salesid | No |
| item_id | STRING | Product/item identifier | itemid | Yes |
| quantity | DECIMAL(18,2) | Quantity ordered | qty | Yes |
| unit_price | DECIMAL(18,2) | Unit sales price | salesprice | Yes |
| line_amount | DECIMAL(18,2) | Extended amount (qty × price) | lineamount | Yes |
| sales_unit | STRING | Unit of measure | salesunit | Yes |
| line_number | DECIMAL(18,2) | Line number in order | linenum | Yes |
| channel_type | STRING | Sales channel (hardcoded 'ONLINE') | Derived | No |
| created_on | TIMESTAMP | Record creation timestamp | createdon | Yes |
| modified_on | TIMESTAMP | Record modification timestamp | modifiedon | Yes |
| source_modified_on | TIMESTAMP | Source system modification time | SinkModifiedOn | No |
| silver_processed_on | TIMESTAMP | Silver layer processing timestamp | System generated | No |

### Partitioning Strategy
- Partition by: `created_on` (monthly partitions)
- Z-Order by: `sales_order_id`, `item_id`

### Key Transformations
- Convert amounts to DECIMAL(18,2)
- Handle negative quantities (returns) appropriately
- Add channel_type = 'ONLINE'
- Calculate derived metrics if needed

---

## 3. silver_store_sales_header

Cleaned brick-and-mortar store transaction headers from RetailTransactionTable.

### Schema

| Column Name | Data Type | Description | Source Column | Nullable |
|-------------|-----------|-------------|---------------|----------|
| transaction_id | STRING | Primary key - Transaction ID | transactionid | No |
| record_id | STRING | Unique record identifier | Id | No |
| store_id | STRING | Store identifier | store | Yes |
| terminal_id | STRING | POS terminal identifier | terminal | Yes |
| channel_id | STRING | Retail channel identifier | channel | Yes |
| business_date | DATE | Business date of transaction | businessdate | Yes |
| currency_code | STRING | Transaction currency | currency | Yes |
| net_amount | DECIMAL(18,2) | Net transaction amount | netamount | Yes |
| gross_amount | DECIMAL(18,2) | Gross transaction amount | grossamount | Yes |
| total_discount_amount | DECIMAL(18,2) | Total discounts applied | totaldiscountamount | Yes |
| tax_amount | DECIMAL(18,2) | Total tax amount | taxamount | Yes |
| transaction_status | INT | Transaction status code | entrystatus | Yes |
| channel_type | STRING | Sales channel (hardcoded 'STORE') | Derived | No |
| created_on | TIMESTAMP | Record creation timestamp | createdon | Yes |
| modified_on | TIMESTAMP | Record modification timestamp | modifiedon | Yes |
| source_modified_on | TIMESTAMP | Source system modification time | SinkModifiedOn | No |
| silver_processed_on | TIMESTAMP | Silver layer processing timestamp | System generated | No |

### Partitioning Strategy
- Partition by: `business_date` (monthly partitions)
- Z-Order by: `transaction_id`, `store_id`

### Key Transformations
- Convert date strings to DATE type
- Convert amounts to DECIMAL(18,2)
- Add channel_type = 'STORE'
- Handle currency nulls (default to base currency if business rule defined)

---

## 4. silver_store_sales_line

Cleaned store transaction line items from RetailTransactionSalesTransacti.

### Schema

| Column Name | Data Type | Description | Source Column | Nullable |
|-------------|-----------|-------------|---------------|----------|
| line_id | STRING | Primary key - Line record ID | Id | No |
| transaction_id | STRING | Foreign key to header | transactionid | No |
| item_id | STRING | Product/item identifier | itemid | Yes |
| quantity | DECIMAL(18,2) | Quantity sold | qty | Yes |
| unit_price | DECIMAL(18,2) | Unit price | price | Yes |
| net_amount | DECIMAL(18,2) | Net line amount | netamount | Yes |
| discount_amount | DECIMAL(18,2) | Line discount amount | discountamount | Yes |
| tax_amount | DECIMAL(18,2) | Line tax amount | taxamount | Yes |
| line_number | DECIMAL(18,2) | Line number in transaction | linenum | Yes |
| channel_type | STRING | Sales channel (hardcoded 'STORE') | Derived | No |
| created_on | TIMESTAMP | Record creation timestamp | createdon | Yes |
| modified_on | TIMESTAMP | Record modification timestamp | modifiedon | Yes |
| source_modified_on | TIMESTAMP | Source system modification time | SinkModifiedOn | No |
| silver_processed_on | TIMESTAMP | Silver layer processing timestamp | System generated | No |

### Partitioning Strategy
- Partition by: `created_on` (monthly partitions)
- Z-Order by: `transaction_id`, `item_id`

### Key Transformations
- Convert amounts to DECIMAL(18,2)
- Handle negative quantities (returns)
- Add channel_type = 'STORE'
- Calculate gross amount if needed (net + tax)

---

## Data Quality Rules

### Validation Checks (Applied during Bronze → Silver)

1. **Primary Key Validation**:
   - Ensure no duplicate sales_order_id in headers
   - Ensure no duplicate line_id in line tables
   
2. **Referential Integrity**:
   - All line items must have matching header records
   - Orphaned lines logged and quarantined
   
3. **Data Type Validation**:
   - Amounts must be numeric
   - Dates must be valid dates
   - Quantities should be reasonable (flag outliers)
   
4. **Business Rule Validation**:
   - line_amount ≈ quantity × unit_price (within tolerance)
   - business_date not in future
   - currency_code in valid list
   
5. **Null Handling**:
   - Key fields (IDs, dates) should not be null
   - Log and flag records with excessive nulls

### Data Quality Metrics Tracked

- Row count by table
- Null percentage by column
- Duplicate key count
- Referential integrity violations
- Data type conversion errors
- Business rule violations

---

## Incremental Load Strategy

### Change Data Capture (CDC)
- Use `SinkModifiedOn` as watermark column
- Track last processed timestamp in metadata table
- Process only records where `SinkModifiedOn > last_watermark`

### Update Logic
- UPSERT pattern (Merge operation in Delta)
- Match on primary key
- Update all columns if source_modified_on is newer
- Insert if key doesn't exist

### Pseudo-code Example
```sql
MERGE INTO silver_online_sales_header AS target
USING (
  SELECT * FROM bronze.salestable 
  WHERE SinkModifiedOn > '${last_watermark}'
) AS source
ON target.sales_order_id = source.salesid
WHEN MATCHED AND source.SinkModifiedOn > target.source_modified_on THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
```

---

## Missing Source Tables to Consider

Based on dashboard requirements, the following additional tables may be needed:

1. **Customer Dimension** (`CustTable`):
   - Customer name, geography, segment
   - Needed for regional analysis
   
2. **Product/Item Dimension** (`InventTable`):
   - Product name, category, brand
   - Needed for product analysis
   
3. **Store Dimension** (`RetailStore`):
   - Store name, location, region
   - Needed for store performance analysis
   
4. **Budget/Target Data**:
   - Daily/monthly sales targets by channel, region, product
   - Needed for actual vs budget comparison
   
5. **Date Dimension**:
   - Calendar dates with fiscal periods, YoY flags
   - Can be generated if not available
   
6. **Currency Exchange Rates**:
   - For multi-currency consolidation
   - Needed if reporting in single currency

---

## Next Steps

1. Implement Silver layer tables in Azure Synapse
2. Build Bronze → Silver ETL pipelines
3. Set up data quality monitoring
4. Configure incremental processing
5. Proceed to Gold layer design
