# Medallion Architecture Implementation for Executive Sales Dashboard

## Project Overview
This project implements a **Medallion Architecture (Bronze → Silver → Gold)** for consolidating online and brick-and-mortar sales data from Dynamics 365 F&O to power an Executive Daily Sales Dashboard in Power BI.

**Implementation Approach**: Modular Jupyter notebooks with PySpark, demonstrating both CSV (development) and Delta Lake (production) patterns.

## Architecture Overview

```
Bronze Layer (Raw Data - Delta/CSV)
    ↓ [Notebook 02: Data Quality & Standardization]
Silver Layer (Cleaned, Standardized - Delta/CSV)
    ↓ [Notebook 03: Star Schema Transformation]
Gold Layer (Business-Ready, Aggregated - Delta/CSV)
    ↓ [Notebook 04/05: Incremental Processing]
Power BI Dashboard (Executive Reporting)
```

## 📋 Challenge Questions - Where to Find Answers

### Question 1: Silver Layer Table Design
**Answer Location**: 
- **Detailed Schema**: `schemas/02_silver_layer_schemas.md`
- **Implementation**: `notebooks/02_bronze_to_silver.ipynb`
- **Summary**: See "Silver Layer Design" section below

**Key Deliverables**:
- ✅ 4 Silver tables designed with assumptions documented
- ✅ Column selection (reduced from 267/287/145/173 to ~15 columns each)
- ✅ Data cleansing & standardization logic implemented
- ✅ Incremental processing strategy using `SinkModifiedOn` watermark

### Question 2: Gold Layer Table Design
**Answer Location**:
- **Detailed Schema**: `schemas/03_gold_layer_schemas.md`
- **Implementation**: `notebooks/03_silver_to_gold.ipynb`
- **Summary**: See "Gold Layer Design" section below

**Key Deliverables**:
- ✅ Star schema with 2 dimension tables and 2 fact tables
- ✅ `fact_sales_detail` for granular analysis
- ✅ `fact_sales_daily_aggregate` for dashboard performance
- ✅ `dim_date` with YoY support
- ✅ `dim_channel` for online vs store split

### Question 3: Incremental Processing from Bronze
**Answer Location**:
- **CSV-based CDC**: `notebooks/04_incremental_processing_cdc.ipynb`
- **Delta Lake CDF**: `notebooks/05_delta_lake_cdc_advanced.ipynb`
- **Summary**: See "Incremental Processing Strategy" section below

**Key Deliverables**:
- ✅ Watermark-based CDC pattern implemented
- ✅ MERGE/UPSERT logic demonstrated
- ✅ Delta Lake Change Data Feed (CDF) version for production
- ✅ Idempotent processing (safe to re-run)

### Question 4: Power BI Dashboard
**Answer Location**:
- **Connection Guide**: `POWER_BI_CONNECTION_GUIDE.md`
- **Dashboard Design**: See "Power BI Dashboard Guide" section below
- **DAX Samples**: Included in connection guide

**Key Deliverables**:
- ✅ Connection instructions for CSV and Delta Lake
- ✅ Sample DAX measures for all required KPIs
- ✅ Dashboard layout recommendations
- ✅ Performance optimization tips

## Data Sources

### Online Sales (D365 F&O)
- **SalesTable**: Sales order headers (100 records, 267 columns)
- **SalesLine**: Sales order line items (100 records, 287 columns)

### Store Sales (D365 Store Commerce/POS)
- **RetailTransactionTable**: Transaction headers (100 records, 145 columns)
- **RetailTransactionSalesTransacti**: Transaction line items (100 records, 173 columns)

## Key Assumptions

### Business Assumptions
1. **Sales Date Definition**:
   - Online Sales: Use `deliverydate` from SalesTable as the sales date
   - Store Sales: Use `businessdate` from RetailTransactionTable as the sales date
   
2. **Revenue Calculation**:
   - Online: `lineamount` from SalesLine (already includes quantity × price)
   - Store: `netamount` from RetailTransactionSalesTransacti (net of discounts)
   
3. **Budget Data**: Not present in source; will create placeholder structure for future integration

4. **Customer Dimension**: Customer information available in `custaccount` field

5. **Product Dimension**: Product information available via `itemid`

### Technical Assumptions
1. **Incremental Processing**: Use `SinkModifiedOn` timestamp for CDC (Change Data Capture)
2. **Data Quality**: Handle nulls, negative quantities (returns), and currency conversions
3. **Delta Lake**: All layers stored as Delta tables for ACID compliance
4. **Time Zone**: All timestamps in UTC (adjust in Silver layer if needed)

## Project Structure

```text
brandbank-take-home-assignment/
├── README.md                                    # This file - project overview
├── requirements.txt                             # Python dependencies
│
├── notebooks/                                   # Jupyter notebooks (MAIN IMPLEMENTATION)
│   ├── 01_setup_and_data_exploration.ipynb     # Data profiling & Bronze layer creation
│   ├── 02_bronze_to_silver.ipynb               # Silver layer ETL (Q1 answer)
│   ├── 03_silver_to_gold.ipynb                 # Gold layer ETL (Q2 answer)
│   ├── 04_incremental_processing_cdc.ipynb     # CSV-based CDC (Q3 answer)
│   └── 05_delta_lake_cdc_advanced.ipynb        # Delta Lake CDF CDC (Production)
│
├── schemas/                                     # Detailed schema documentation
│   ├── 02_silver_layer_schemas.md              # Silver layer table definitions
│   └── 03_gold_layer_schemas.md                # Gold layer table definitions
│
├── scripts/                                     # Standalone Python scripts (legacy)
│   ├── 01_data_analysis.py
│   ├── convert_xlsx_to_csv.py
│   └── 04_incremental_processing.py
│
└── data/                                        # Data files & outputs
    ├── input/                                   # Original Excel data
    ├── input_csv/                               # CSV source files
    ├── bronze/                                  # Bronze layer (raw CSV)
    ├── silver/                                  # Silver layer (cleaned CSV)
    ├── gold/                                    # Gold layer (star schema CSV)
    ├── delta/                                   # Delta Lake format (for production)
    └── metadata/                                # Watermark tracking for CDC
```

## 🚀 Quick Start Guide

### For Reviewers: How to Read This Solution

**Option 1: Read Documentation First** (Recommended)
1. Start with `SOLUTION_SUMMARY.md` for executive overview
2. Read `CHALLENGE.MD` to see detailed answers with cross-references
3. Review schema files: `schemas/02_silver_layer_schemas.md` and `schemas/03_gold_layer_schemas.md`
4. Read `POWER_BI_CONNECTION_GUIDE.md` for dashboard instructions

**Option 2: Run Notebooks Interactively** (Hands-on)
1. Install dependencies: `pip install -r requirements.txt`
2. Open and run notebooks in order (01 → 02 → 03 → 04)
3. Each notebook has markdown explanations and executable code cells
4. All notebooks are self-contained and can be run independently

**Option 3: Review Code & Output** (Quick scan)
1. Browse through notebook files to see code structure
2. Check `data/gold/` directory for output files
3. Review `POWER_BI_CONNECTION_GUIDE.md` for final dashboard

### Setup Instructions

#### Prerequisites
- Python 3.8+
- Java 8+ (for PySpark)
- Jupyter Notebook or VS Code with Jupyter extension
- 2GB free disk space

#### Installation
```bash
# Clone repository
cd brandbank-take-home-assignment

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify PySpark installation
python -c "from pyspark.sql import SparkSession; print('PySpark OK')"
```

#### Running the Notebooks

**Step 1: Data Exploration & Bronze Layer**
```bash
jupyter notebook notebooks/01_setup_and_data_exploration.ipynb
```
- Profiles source data (row counts, column types, nulls)
- Creates Bronze layer from CSV files
- Output: `data/bronze/` directory

**Step 2: Bronze → Silver Transformation** (Answer to Q1)
```bash
jupyter notebook notebooks/02_bronze_to_silver.ipynb
```
- Implements Silver layer schema design
- Data cleansing & standardization
- Output: `data/silver/` directory + schema documentation

**Step 3: Silver → Gold Transformation** (Answer to Q2)
```bash
jupyter notebook notebooks/03_silver_to_gold.ipynb
```
- Creates star schema (fact + dimension tables)
- Business logic & aggregations
- Output: `data/gold/` directory

**Step 4: Incremental Processing** (Answer to Q3)
```bash
jupyter notebook notebooks/04_incremental_processing_cdc.ipynb
```
- Watermark-based CDC pattern
- MERGE/UPSERT simulation
- Output: Updated Silver tables + watermark metadata

**Step 5: Production CDC (Optional)**
```bash
jupyter notebook notebooks/05_delta_lake_cdc_advanced.ipynb
```
- Delta Lake Change Data Feed demonstration
- Production-ready incremental processing
- Output: `data/delta/` directory (not tested without Delta environment)

## Silver Layer Design

### Tables Created

1. **online_sales_header** (from SalesTable)
   - Primary Key: `sales_order_id`
   - 16 columns: order details, customer info, dates, amounts
   - Cleansed from 267 source columns

2. **online_sales_line** (from SalesLine)
   - Primary Key: `line_id`
   - Foreign Key: `sales_order_id`
   - 13 columns: product, quantity, pricing, discounts

3. **store_sales_header** (from RetailTransactionTable)
   - Primary Key: `transaction_id`
   - 16 columns: store info, transaction details, amounts
   - Cleansed from 145 source columns

4. **store_sales_line** (from RetailTransactionSalesTransacti)
   - Primary Key: `line_id`
   - Foreign Key: `transaction_id`
   - 13 columns: product, quantity, pricing, discounts
   - Cleansed from 173 source columns

### Key Design Principles

1. **Data Cleansing**: Remove technical columns, handle nulls, validate data types
2. **Standardization**: snake_case naming, consistent types (STRING, INT, DECIMAL, TIMESTAMP)
3. **Column Selection**: Keep only business-relevant columns (~95% reduction)
4. **Audit Columns**: Add `silver_processed_on` for tracking
5. **CDC Support**: Preserve `source_modified_on` for incremental processing

## Gold Layer Design

### Star Schema Overview

```text
                    dim_date
                        ↑
                        |
    dim_channel → fact_sales_detail
                        |
                        ↓
            fact_sales_daily_aggregate
```

### Dimension Tables

1. **dim_date**
   - Primary Key: `date_key` (INT, YYYYMMDD format)
   - 17 columns: date, year, quarter, month, week, day, fiscal calendar
   - Special: `year_ago_date_key` for YoY analysis
   - Date range: 2020-01-01 to 2030-12-31

2. **dim_channel**
   - Primary Key: `channel_key` (INT)
   - 4 columns: channel_key, channel_code, channel_name, channel_type
   - Values: 1=ONLINE, 2=STORE

### Fact Tables

1. **fact_sales_detail** (Granular transactions)
   - Grain: One row per transaction line item
   - Primary Key: `transaction_key`
   - Foreign Keys: `date_key`, `channel_key`
   - 19 columns with measures:
     - Quantities: `quantity`
     - Amounts: `unit_price`, `gross_amount`, `discount_amount`, `net_amount`, `tax_amount`, `total_amount`
     - Flags: `is_return`, `has_discount`
   - Purpose: Detailed drill-down analysis

2. **fact_sales_daily_aggregate** (Pre-aggregated for performance)
   - Grain: One row per date-channel combination
   - Composite Key: `date_key` + `channel_key`
   - 15 columns with measures:
     - Counts: `transaction_count`, `line_item_count`, `unique_customer_count`
     - Sums: `total_quantity`, `total_gross_amount`, `total_discount_amount`, `total_net_amount`, `total_tax_amount`, `total_sales_amount`
     - Returns: `return_count`, `return_amount`
   - Purpose: Fast dashboard KPIs (80% of queries)

### Business Rules Implemented

- **Sales Date**: Online uses `delivery_date`, Store uses `business_date`
- **Revenue**: Net of discounts, includes tax
- **Returns**: Identified by negative quantity
- **Channel Unification**: Both online and store in single fact table

## Incremental Processing Strategy

### Watermark-Based CDC Pattern

```text
┌─────────────────────────────────────────────────────────────┐
│ Metadata Table (data/metadata/watermarks)                  │
│ ┌──────────────────┬────────┬─────────────────────────┐   │
│ │ table_name       │ layer  │ watermark_timestamp     │   │
│ ├──────────────────┼────────┼─────────────────────────┤   │
│ │ online_sales_hdr │ silver │ 2026-01-16 17:19:47     │   │
│ └──────────────────┴────────┴─────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ Bronze Layer (Read Changes)                                 │
│ SELECT * FROM bronze_table                                  │
│ WHERE SinkModifiedOn > last_watermark                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ Transform & MERGE into Silver                               │
│ UPSERT: Update if exists (and newer), Insert if new        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ Update Watermark                                            │
│ watermark_timestamp = MAX(SinkModifiedOn)                   │
└─────────────────────────────────────────────────────────────┘
```

### Two Implementation Approaches

**Approach 1: CSV-based (Notebook 04)**
- Watermark stored in CSV file
- Append-only incremental writes
- Manual handling of Spark caching issues
- Good for: Development, testing, small datasets

**Approach 2: Delta Lake CDF (Notebook 05)**
- Change Data Feed automatically tracks changes
- Native MERGE operation with ACID guarantees
- No caching issues
- Version-based watermarks (not timestamp)
- Good for: Production, large datasets, Azure Synapse/Databricks
