# Gold Layer Table Schemas

## Overview
The Gold layer implements a star schema optimized for Power BI DirectQuery. It consolidates online and store sales into unified fact tables and provides dimension tables for slicing and dicing.

---

## Design Principles

1. **Star Schema**: Fact tables surrounded by dimension tables
2. **Denormalization**: Minimize joins for query performance
3. **Pre-aggregation**: Daily aggregates for dashboard performance
4. **DirectQuery Optimization**: Proper indexing, partitioning, data types
5. **Business Logic**: All calculations applied at this layer
6. **Single Source of Truth**: Unified view across all channels

---

## Architecture

```
Dimension Tables (Type-2 SCD where applicable)
├── dim_date
├── dim_product
├── dim_customer
├── dim_store
└── dim_channel

Fact Tables
├── fact_sales_detail (Granular transactions)
└── fact_sales_daily_aggregate (Pre-aggregated for dashboards)

Budget/Target Tables
└── fact_sales_budget (Future integration)
```

---

## Dimension Tables

### 1. dim_date

Date dimension for time-based analysis, including YoY comparison support.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| date_key | INT | Primary key (YYYYMMDD format) | No |
| full_date | DATE | Actual date | No |
| year | INT | Calendar year | No |
| quarter | INT | Calendar quarter (1-4) | No |
| month | INT | Month number (1-12) | No |
| month_name | STRING | Month name (January, etc.) | No |
| week_of_year | INT | ISO week number | No |
| day_of_month | INT | Day of month (1-31) | No |
| day_of_week | INT | Day of week (1=Monday, 7=Sunday) | No |
| day_name | STRING | Day name (Monday, etc.) | No |
| is_weekend | BOOLEAN | Weekend flag | No |
| is_holiday | BOOLEAN | Holiday flag | No |
| fiscal_year | INT | Fiscal year | No |
| fiscal_quarter | INT | Fiscal quarter | No |
| fiscal_period | INT | Fiscal period/month | No |
| year_ago_date | DATE | Same date last year (for YoY) | No |
| year_ago_date_key | INT | Date key for last year | No |

#### Key Features
- Supports YoY comparisons via `year_ago_date`
- Fiscal calendar support
- Can span 5+ years for historical analysis

---

### 2. dim_product

Product dimension for item-level analysis.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| product_key | STRING | Primary key (surrogate key) | No |
| item_id | STRING | Business key from source | No |
| product_name | STRING | Product description | Yes |
| product_category | STRING | Product category | Yes |
| product_subcategory | STRING | Product subcategory | Yes |
| brand | STRING | Brand name | Yes |
| product_line | STRING | Product line | Yes |
| unit_of_measure | STRING | Primary UOM | Yes |
| is_active | BOOLEAN | Active product flag | No |
| effective_from | TIMESTAMP | SCD Type-2 start date | No |
| effective_to | TIMESTAMP | SCD Type-2 end date | Yes |
| is_current | BOOLEAN | Current record flag | No |

#### Key Features
- Type-2 SCD for product attribute changes
- Hierarchical product classification
- Source: `InventTable` (to be added)

---

### 3. dim_customer

Customer dimension for customer segmentation and regional analysis.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| customer_key | STRING | Primary key (surrogate key) | No |
| customer_account | STRING | Business key from source | No |
| customer_name | STRING | Customer name | Yes |
| customer_group | STRING | Customer grouping | Yes |
| customer_segment | STRING | Customer segment | Yes |
| country | STRING | Country | Yes |
| region | STRING | Geographic region | Yes |
| city | STRING | City | Yes |
| postal_code | STRING | Postal/ZIP code | Yes |
| is_active | BOOLEAN | Active customer flag | No |
| effective_from | TIMESTAMP | SCD Type-2 start date | No |
| effective_to | TIMESTAMP | SCD Type-2 end date | Yes |
| is_current | BOOLEAN | Current record flag | No |

#### Key Features
- Type-2 SCD for customer attribute changes
- Geographic hierarchy for regional analysis
- Source: `CustTable` (to be added)

---

### 4. dim_store

Store dimension for brick-and-mortar location analysis.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| store_key | STRING | Primary key (surrogate key) | No |
| store_id | STRING | Business key from source | No |
| store_name | STRING | Store name | Yes |
| store_type | STRING | Store type/format | Yes |
| country | STRING | Country | Yes |
| region | STRING | Geographic region | Yes |
| city | STRING | City | Yes |
| postal_code | STRING | Postal/ZIP code | Yes |
| opening_date | DATE | Store opening date | Yes |
| is_active | BOOLEAN | Active store flag | No |
| effective_from | TIMESTAMP | SCD Type-2 start date | No |
| effective_to | TIMESTAMP | SCD Type-2 end date | Yes |
| is_current | BOOLEAN | Current record flag | No |

#### Key Features
- Type-2 SCD for store attribute changes
- Geographic hierarchy
- Source: `RetailStore` (to be added)

---

### 5. dim_channel

Sales channel dimension (simplified, could be static reference table).

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| channel_key | INT | Primary key | No |
| channel_code | STRING | Channel code | No |
| channel_name | STRING | Channel name | No |
| channel_description | STRING | Detailed description | Yes |

#### Data

| channel_key | channel_code | channel_name | channel_description |
|-------------|--------------|--------------|---------------------|
| 1 | ONLINE | Online Sales | Website and e-commerce platform |
| 2 | STORE | Store Sales | Brick-and-mortar retail stores |

---

## Fact Tables

### 6. fact_sales_detail

Granular sales transaction fact table consolidating both online and store sales at line-item level.

#### Schema

| Column Name | Data Type | Description | Source | Nullable |
|-------------|-----------|-------------|--------|----------|
| transaction_key | STRING | Primary key (surrogate) | Generated | No |
| date_key | INT | Foreign key to dim_date | Derived | No |
| product_key | STRING | Foreign key to dim_product | Lookup | Yes |
| customer_key | STRING | Foreign key to dim_customer | Lookup | Yes |
| store_key | STRING | Foreign key to dim_store | Lookup | Yes |
| channel_key | INT | Foreign key to dim_channel | Derived | No |
| transaction_id | STRING | Business transaction ID | Source | No |
| line_number | INT | Line number within transaction | Source | No |
| transaction_date | DATE | Transaction date | Derived | No |
| quantity | DECIMAL(18,2) | Quantity sold | Source | No |
| unit_price | DECIMAL(18,2) | Unit price | Source | No |
| gross_amount | DECIMAL(18,2) | Gross line amount | Calculated | No |
| discount_amount | DECIMAL(18,2) | Discount amount | Source/Calculated | No |
| net_amount | DECIMAL(18,2) | Net sales amount | Source | No |
| tax_amount | DECIMAL(18,2) | Tax amount | Source/Calculated | No |
| total_amount | DECIMAL(18,2) | Total (net + tax) | Calculated | No |
| currency_code | STRING | Transaction currency | Source | No |
| is_return | BOOLEAN | Return transaction flag | Derived | No |
| source_system | STRING | ONLINE or STORE | Source | No |

#### Partitioning Strategy
- Partition by: `date_key` (monthly partitions)
- Z-Order by: `channel_key`, `product_key`, `customer_key`

#### Key Transformations
1. **Union**: Combine online and store sales
2. **Date Key**: Convert dates to INT format (YYYYMMDD)
3. **Dimension Lookups**: Join to get surrogate keys
4. **Calculated Fields**:
   - `gross_amount = quantity × unit_price`
   - `total_amount = net_amount + tax_amount`
   - `is_return = (quantity < 0)`

#### Data Lineage
```
Online Sales:
  silver_online_sales_line + silver_online_sales_header
  → JOIN on sales_order_id
  → UNION with Store Sales

Store Sales:
  silver_store_sales_line + silver_store_sales_header
  → JOIN on transaction_id
  → UNION with Online Sales
```

---

### 7. fact_sales_daily_aggregate

Pre-aggregated daily sales fact table optimized for dashboard queries.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| date_key | INT | Foreign key to dim_date | No |
| channel_key | INT | Foreign key to dim_channel | No |
| product_key | STRING | Foreign key to dim_product | Yes |
| customer_key | STRING | Foreign key to dim_customer | Yes |
| store_key | STRING | Foreign key to dim_store | Yes |
| transaction_count | INT | Number of transactions | No |
| line_item_count | INT | Number of line items | No |
| total_quantity | DECIMAL(18,2) | Total quantity sold | No |
| total_gross_amount | DECIMAL(18,2) | Total gross sales | No |
| total_discount_amount | DECIMAL(18,2) | Total discounts | No |
| total_net_amount | DECIMAL(18,2) | Total net sales | No |
| total_tax_amount | DECIMAL(18,2) | Total tax | No |
| total_sales_amount | DECIMAL(18,2) | Total sales (net + tax) | No |
| return_count | INT | Number of returns | No |
| return_amount | DECIMAL(18,2) | Total return amount | No |
| unique_customer_count | INT | Distinct customers | No |

#### Composite Key
- `date_key` + `channel_key` + `product_key` + `customer_key` + `store_key`

#### Partitioning Strategy
- Partition by: `date_key` (monthly partitions)
- Z-Order by: `channel_key`, `date_key`

#### Aggregation Logic
```sql
SELECT 
  date_key,
  channel_key,
  product_key,
  customer_key,
  store_key,
  COUNT(DISTINCT transaction_id) as transaction_count,
  COUNT(*) as line_item_count,
  SUM(quantity) as total_quantity,
  SUM(gross_amount) as total_gross_amount,
  SUM(discount_amount) as total_discount_amount,
  SUM(net_amount) as total_net_amount,
  SUM(tax_amount) as total_tax_amount,
  SUM(total_amount) as total_sales_amount,
  SUM(CASE WHEN is_return THEN 1 ELSE 0 END) as return_count,
  SUM(CASE WHEN is_return THEN net_amount ELSE 0 END) as return_amount,
  COUNT(DISTINCT customer_key) as unique_customer_count
FROM fact_sales_detail
GROUP BY date_key, channel_key, product_key, customer_key, store_key
```

#### Purpose
- Optimized for dashboard queries
- Reduced scan volume for DirectQuery
- Pre-calculated metrics

---

### 8. fact_sales_budget (Future Integration)

Budget/target data for actual vs. budget comparison.

#### Schema

| Column Name | Data Type | Description | Nullable |
|-------------|-----------|-------------|----------|
| date_key | INT | Foreign key to dim_date | No |
| channel_key | INT | Foreign key to dim_channel | No |
| product_key | STRING | Foreign key to dim_product | Yes |
| region | STRING | Geographic region | Yes |
| budget_amount | DECIMAL(18,2) | Budgeted sales amount | No |
| target_quantity | DECIMAL(18,2) | Target quantity | No |
| budget_version | STRING | Budget version/scenario | No |
| created_date | DATE | Budget creation date | No |

#### Key Features
- Multiple budget versions/scenarios
- Can be monthly or daily granularity
- Source: TBD (finance system)

---

## Power BI Optimization Features

### 1. Data Types
- Use appropriate data types to minimize memory:
  - INT for keys where possible
  - DECIMAL(18,2) for amounts (not FLOAT)
  - DATE for dates (not TIMESTAMP unless time needed)

### 2. Indexing
- Primary keys on all dimension tables
- Foreign keys on fact tables
- Covering indexes on frequently filtered columns

### 3. Partitioning
- Monthly partitions on fact tables by date_key
- Enable partition elimination in queries

### 4. Denormalization
- Include commonly used dimension attributes in fact table
- Reduce joins in DirectQuery mode

### 5. Aggregations
- Use `fact_sales_daily_aggregate` for high-level visuals
- Fall back to `fact_sales_detail` for drill-down

### 6. Incremental Refresh
- Configure in Power BI for fact tables
- Keep recent data in memory, archive older data

---

## Key Metrics & Calculations

### Sales Metrics
```
Total Sales = SUM(fact_sales_daily_aggregate[total_sales_amount])
Online Sales = SUM(fact_sales_daily_aggregate[total_sales_amount]) WHERE channel_key = 1
Store Sales = SUM(fact_sales_daily_aggregate[total_sales_amount]) WHERE channel_key = 2
```

### Budget Variance
```
Budget Variance = [Total Sales] - [Budget Amount]
Budget Variance % = [Budget Variance] / [Budget Amount]
```

### Year-over-Year
```
YoY Sales Growth = [Total Sales] - [Total Sales LY]
YoY Sales Growth % = [YoY Sales Growth] / [Total Sales LY]

Where [Total Sales LY] uses dim_date[year_ago_date_key] relationship
```

### Channel Mix
```
Online % = [Online Sales] / [Total Sales]
Store % = [Store Sales] / [Total Sales]
```

---

## Relationships (for Power BI Model)

### Star Schema Relationships

```
fact_sales_detail
  ├─ dim_date (date_key → date_key) [Many-to-One]
  ├─ dim_product (product_key → product_key) [Many-to-One]
  ├─ dim_customer (customer_key → customer_key) [Many-to-One]
  ├─ dim_store (store_key → store_key) [Many-to-One]
  └─ dim_channel (channel_key → channel_key) [Many-to-One]

fact_sales_daily_aggregate
  ├─ dim_date (date_key → date_key) [Many-to-One]
  ├─ dim_product (product_key → product_key) [Many-to-One]
  ├─ dim_customer (customer_key → customer_key) [Many-to-One]
  ├─ dim_store (store_key → store_key) [Many-to-One]
  └─ dim_channel (channel_key → channel_key) [Many-to-One]

fact_sales_budget
  ├─ dim_date (date_key → date_key) [Many-to-One]
  ├─ dim_channel (channel_key → channel_key) [Many-to-One]
  └─ dim_product (product_key → product_key) [Many-to-One]
```

### YoY Self-Relationship
```
dim_date[date_key] ──→ dim_date[year_ago_date_key] (inactive relationship)
```
Activated in DAX measures for YoY calculations.

---

## DirectQuery Best Practices

1. **Query Folding**: Ensure all transformations push down to source
2. **Row-Level Security**: Implement at data source level
3. **Composite Model**: Consider Import for dimensions, DirectQuery for facts
4. **Reduce Cardinality**: Use dimension keys instead of text in fact tables
5. **Avoid Calculated Columns**: Use measures instead (computed at query time)
6. **Index Strategy**: Index all FK columns and frequently filtered columns
7. **Query Optimization**: Monitor slow queries and optimize

---

## Missing Data Elements

To fully implement the Gold layer, we need:

1. **dim_product** source data (`InventTable`):
   - Product names, categories, brands
   
2. **dim_customer** source data (`CustTable`):
   - Customer names, segments, geography
   
3. **dim_store** source data (`RetailStore`):
   - Store names, locations
   
4. **fact_sales_budget** source:
   - Sales targets by channel/region/product
   
5. **Currency Exchange Rates**:
   - For multi-currency consolidation to reporting currency

---

## Next Steps

1. Implement Gold layer tables in Azure Synapse
2. Build Silver → Gold ETL pipelines
3. Create Power BI data model
4. Implement DAX measures
5. Build dashboard visualizations
6. Configure incremental refresh
7. Set up Row-Level Security (RLS)
8. Performance testing and optimization
