"""
Incremental Processing Pipeline: Bronze → Silver → Gold
This script demonstrates the complete medallion architecture data flow
with incremental CDC-based processing using Delta Lake.

Environment: Azure Synapse Analytics (PySpark)
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, lit, current_timestamp, to_date, date_format,
    when, coalesce, sum as _sum, count as _count, countDistinct
)
from pyspark.sql.types import DecimalType
from delta.tables import DeltaTable
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MedallionPipeline:
    """
    Medallion Architecture ETL Pipeline
    Implements Bronze → Silver → Gold data flow with incremental processing
    """
    
    def __init__(self, spark, bronze_path, silver_path, gold_path, metadata_path):
        self.spark = spark
        self.bronze_path = bronze_path
        self.silver_path = silver_path
        self.gold_path = gold_path
        self.metadata_path = metadata_path
        
    # ============================================================================
    # METADATA MANAGEMENT
    # ============================================================================
    
    def get_last_watermark(self, table_name, layer):
        """
        Get the last processed watermark timestamp for incremental loading
        """
        try:
            watermark_df = self.spark.read.format("delta").load(
                f"{self.metadata_path}/watermarks"
            )
            result = watermark_df.filter(
                (col("table_name") == table_name) & (col("layer") == layer)
            ).select("watermark_timestamp").first()
            
            if result:
                return result["watermark_timestamp"]
            else:
                # Return epoch start for initial load
                return "1900-01-01 00:00:00"
        except Exception as e:
            logger.warning(f"No watermark found for {table_name}, starting from beginning: {e}")
            return "1900-01-01 00:00:00"
    
    def update_watermark(self, table_name, layer, watermark_timestamp):
        """
        Update the watermark after successful processing
        """
        watermark_data = self.spark.createDataFrame([
            (table_name, layer, watermark_timestamp, current_timestamp())
        ], ["table_name", "layer", "watermark_timestamp", "updated_at"])
        
        watermark_data.write.format("delta").mode("append").save(
            f"{self.metadata_path}/watermarks"
        )
        logger.info(f"Updated watermark for {table_name} ({layer}): {watermark_timestamp}")
    
    # ============================================================================
    # BRONZE TO SILVER: DATA CLEANSING & STANDARDIZATION
    # ============================================================================
    
    def bronze_to_silver_online_sales_header(self):
        """
        Transform Bronze SalesTable → Silver online_sales_header
        """
        logger.info("Processing: Bronze → Silver (Online Sales Header)")
        
        # Get last watermark
        last_watermark = self.get_last_watermark("online_sales_header", "silver")
        
        # Read incremental data from Bronze
        bronze_df = self.spark.read.format("delta").load(
            f"{self.bronze_path}/salestable"
        ).filter(col("SinkModifiedOn") > last_watermark)
        
        if bronze_df.count() == 0:
            logger.info("No new records to process")
            return
        
        # Transform to Silver schema
        silver_df = bronze_df.select(
            col("salesid").alias("sales_order_id"),
            col("Id").alias("record_id"),
            col("custaccount").alias("customer_account"),
            col("invoiceaccount").alias("invoice_account"),
            to_date(col("createdon")).alias("order_date"),
            to_date(col("deliverydate")).alias("delivery_date"),
            col("currencycode").alias("currency_code"),
            col("salespoolid").alias("sales_pool_id"),
            col("salesgroup").alias("sales_group"),
            col("salesstatus").alias("sales_status"),
            col("salestype").alias("sales_type"),
            lit("ONLINE").alias("channel_type"),
            col("createdon").alias("created_on"),
            col("modifiedon").alias("modified_on"),
            col("SinkModifiedOn").alias("source_modified_on"),
            current_timestamp().alias("silver_processed_on")
        )
        
        # Write to Silver with MERGE (UPSERT)
        silver_table_path = f"{self.silver_path}/online_sales_header"
        
        if DeltaTable.isDeltaTable(self.spark, silver_table_path):
            # Merge for updates
            silver_table = DeltaTable.forPath(self.spark, silver_table_path)
            
            silver_table.alias("target").merge(
                silver_df.alias("source"),
                "target.sales_order_id = source.sales_order_id"
            ).whenMatchedUpdate(
                condition="source.source_modified_on > target.source_modified_on",
                set={
                    "customer_account": col("source.customer_account"),
                    "invoice_account": col("source.invoice_account"),
                    "order_date": col("source.order_date"),
                    "delivery_date": col("source.delivery_date"),
                    "currency_code": col("source.currency_code"),
                    "sales_pool_id": col("source.sales_pool_id"),
                    "sales_group": col("source.sales_group"),
                    "sales_status": col("source.sales_status"),
                    "sales_type": col("source.sales_type"),
                    "modified_on": col("source.modified_on"),
                    "source_modified_on": col("source.source_modified_on"),
                    "silver_processed_on": current_timestamp()
                }
            ).whenNotMatchedInsertAll().execute()
        else:
            # Initial load
            silver_df.write.format("delta").mode("overwrite").save(silver_table_path)
        
        # Update watermark
        max_watermark = bronze_df.agg({"SinkModifiedOn": "max"}).first()[0]
        self.update_watermark("online_sales_header", "silver", str(max_watermark))
        
        logger.info(f"Processed {silver_df.count()} records to Silver (Online Sales Header)")
    
    def bronze_to_silver_online_sales_line(self):
        """
        Transform Bronze SalesLine → Silver online_sales_line
        """
        logger.info("Processing: Bronze → Silver (Online Sales Line)")
        
        last_watermark = self.get_last_watermark("online_sales_line", "silver")
        
        bronze_df = self.spark.read.format("delta").load(
            f"{self.bronze_path}/salesline"
        ).filter(col("SinkModifiedOn") > last_watermark)
        
        if bronze_df.count() == 0:
            logger.info("No new records to process")
            return
        
        silver_df = bronze_df.select(
            col("Id").alias("line_id"),
            col("salesid").alias("sales_order_id"),
            col("itemid").alias("item_id"),
            col("qty").cast(DecimalType(18, 2)).alias("quantity"),
            col("salesprice").cast(DecimalType(18, 2)).alias("unit_price"),
            col("lineamount").cast(DecimalType(18, 2)).alias("line_amount"),
            col("salesunit").alias("sales_unit"),
            col("linenum").cast(DecimalType(18, 2)).alias("line_number"),
            lit("ONLINE").alias("channel_type"),
            col("createdon").alias("created_on"),
            col("modifiedon").alias("modified_on"),
            col("SinkModifiedOn").alias("source_modified_on"),
            current_timestamp().alias("silver_processed_on")
        )
        
        silver_table_path = f"{self.silver_path}/online_sales_line"
        
        if DeltaTable.isDeltaTable(self.spark, silver_table_path):
            silver_table = DeltaTable.forPath(self.spark, silver_table_path)
            
            silver_table.alias("target").merge(
                silver_df.alias("source"),
                "target.line_id = source.line_id"
            ).whenMatchedUpdate(
                condition="source.source_modified_on > target.source_modified_on",
                set={col_name: col(f"source.{col_name}") for col_name in silver_df.columns if col_name != "line_id"}
            ).whenNotMatchedInsertAll().execute()
        else:
            silver_df.write.format("delta").mode("overwrite").save(silver_table_path)
        
        max_watermark = bronze_df.agg({"SinkModifiedOn": "max"}).first()[0]
        self.update_watermark("online_sales_line", "silver", str(max_watermark))
        
        logger.info(f"Processed {silver_df.count()} records to Silver (Online Sales Line)")
    
    def bronze_to_silver_store_sales_header(self):
        """
        Transform Bronze RetailTransactionTable → Silver store_sales_header
        """
        logger.info("Processing: Bronze → Silver (Store Sales Header)")
        
        last_watermark = self.get_last_watermark("store_sales_header", "silver")
        
        bronze_df = self.spark.read.format("delta").load(
            f"{self.bronze_path}/retailtransactiontable"
        ).filter(col("SinkModifiedOn") > last_watermark)
        
        if bronze_df.count() == 0:
            logger.info("No new records to process")
            return
        
        silver_df = bronze_df.select(
            col("transactionid").alias("transaction_id"),
            col("Id").alias("record_id"),
            col("store").alias("store_id"),
            col("terminal").alias("terminal_id"),
            col("channel").alias("channel_id"),
            to_date(col("businessdate")).alias("business_date"),
            col("currency").alias("currency_code"),
            col("netamount").cast(DecimalType(18, 2)).alias("net_amount"),
            col("grossamount").cast(DecimalType(18, 2)).alias("gross_amount"),
            coalesce(col("totaldiscountamount"), lit(0)).cast(DecimalType(18, 2)).alias("total_discount_amount"),
            coalesce(col("taxamount"), lit(0)).cast(DecimalType(18, 2)).alias("tax_amount"),
            col("entrystatus").alias("transaction_status"),
            lit("STORE").alias("channel_type"),
            col("createdon").alias("created_on"),
            col("modifiedon").alias("modified_on"),
            col("SinkModifiedOn").alias("source_modified_on"),
            current_timestamp().alias("silver_processed_on")
        )
        
        silver_table_path = f"{self.silver_path}/store_sales_header"
        
        if DeltaTable.isDeltaTable(self.spark, silver_table_path):
            silver_table = DeltaTable.forPath(self.spark, silver_table_path)
            silver_table.alias("target").merge(
                silver_df.alias("source"),
                "target.transaction_id = source.transaction_id"
            ).whenMatchedUpdate(
                condition="source.source_modified_on > target.source_modified_on",
                set={col_name: col(f"source.{col_name}") for col_name in silver_df.columns if col_name != "transaction_id"}
            ).whenNotMatchedInsertAll().execute()
        else:
            silver_df.write.format("delta").mode("overwrite").save(silver_table_path)
        
        max_watermark = bronze_df.agg({"SinkModifiedOn": "max"}).first()[0]
        self.update_watermark("store_sales_header", "silver", str(max_watermark))
        
        logger.info(f"Processed {silver_df.count()} records to Silver (Store Sales Header)")
    
    def bronze_to_silver_store_sales_line(self):
        """
        Transform Bronze RetailTransactionSalesTransacti → Silver store_sales_line
        """
        logger.info("Processing: Bronze → Silver (Store Sales Line)")
        
        last_watermark = self.get_last_watermark("store_sales_line", "silver")
        
        bronze_df = self.spark.read.format("delta").load(
            f"{self.bronze_path}/retailtransactionsalestransacti"
        ).filter(col("SinkModifiedOn") > last_watermark)
        
        if bronze_df.count() == 0:
            logger.info("No new records to process")
            return
        
        silver_df = bronze_df.select(
            col("Id").alias("line_id"),
            col("transactionid").alias("transaction_id"),
            col("itemid").alias("item_id"),
            col("qty").cast(DecimalType(18, 2)).alias("quantity"),
            col("price").cast(DecimalType(18, 2)).alias("unit_price"),
            col("netamount").cast(DecimalType(18, 2)).alias("net_amount"),
            coalesce(col("discountamount"), lit(0)).cast(DecimalType(18, 2)).alias("discount_amount"),
            coalesce(col("taxamount"), lit(0)).cast(DecimalType(18, 2)).alias("tax_amount"),
            col("linenum").cast(DecimalType(18, 2)).alias("line_number"),
            lit("STORE").alias("channel_type"),
            col("createdon").alias("created_on"),
            col("modifiedon").alias("modified_on"),
            col("SinkModifiedOn").alias("source_modified_on"),
            current_timestamp().alias("silver_processed_on")
        )
        
        silver_table_path = f"{self.silver_path}/store_sales_line"
        
        if DeltaTable.isDeltaTable(self.spark, silver_table_path):
            silver_table = DeltaTable.forPath(self.spark, silver_table_path)
            silver_table.alias("target").merge(
                silver_df.alias("source"),
                "target.line_id = source.line_id"
            ).whenMatchedUpdate(
                condition="source.source_modified_on > target.source_modified_on",
                set={col_name: col(f"source.{col_name}") for col_name in silver_df.columns if col_name != "line_id"}
            ).whenNotMatchedInsertAll().execute()
        else:
            silver_df.write.format("delta").mode("overwrite").save(silver_table_path)
        
        max_watermark = bronze_df.agg({"SinkModifiedOn": "max"}).first()[0]
        self.update_watermark("store_sales_line", "silver", str(max_watermark))
        
        logger.info(f"Processed {silver_df.count()} records to Silver (Store Sales Line)")
    
    # ============================================================================
    # SILVER TO GOLD: BUSINESS AGGREGATION & STAR SCHEMA
    # ============================================================================
    
    def silver_to_gold_fact_sales_detail(self):
        """
        Create Gold fact_sales_detail from Silver tables
        Consolidates online and store sales into unified fact table
        """
        logger.info("Processing: Silver → Gold (Fact Sales Detail)")
        
        # Read Online Sales
        online_header = self.spark.read.format("delta").load(
            f"{self.silver_path}/online_sales_header"
        )
        online_line = self.spark.read.format("delta").load(
            f"{self.silver_path}/online_sales_line"
        )
        
        # Join online header + line
        online_sales = online_line.join(
            online_header.select("sales_order_id", "customer_account", "delivery_date", "currency_code"),
            "sales_order_id",
            "left"
        ).select(
            col("line_id").alias("transaction_key"),
            date_format(coalesce(col("delivery_date"), col("order_date")), "yyyyMMdd").cast("int").alias("date_key"),
            col("item_id").alias("product_key"),  # Would join to dim_product in production
            col("customer_account").alias("customer_key"),  # Would join to dim_customer
            lit(None).alias("store_key"),  # Online has no store
            lit(1).alias("channel_key"),  # 1 = ONLINE
            col("sales_order_id").alias("transaction_id"),
            col("line_number").cast("int"),
            coalesce(col("delivery_date"), to_date(col("created_on"))).alias("transaction_date"),
            col("quantity"),
            col("unit_price"),
            (col("quantity") * col("unit_price")).alias("gross_amount"),
            lit(0).cast(DecimalType(18, 2)).alias("discount_amount"),
            col("line_amount").alias("net_amount"),
            lit(0).cast(DecimalType(18, 2)).alias("tax_amount"),
            col("line_amount").alias("total_amount"),
            col("currency_code"),
            when(col("quantity") < 0, True).otherwise(False).alias("is_return"),
            lit("ONLINE").alias("source_system")
        )
        
        # Read Store Sales
        store_header = self.spark.read.format("delta").load(
            f"{self.silver_path}/store_sales_header"
        )
        store_line = self.spark.read.format("delta").load(
            f"{self.silver_path}/store_sales_line"
        )
        
        # Join store header + line
        store_sales = store_line.join(
            store_header.select("transaction_id", "store_id", "business_date", "currency_code"),
            "transaction_id",
            "left"
        ).select(
            col("line_id").alias("transaction_key"),
            date_format(coalesce(col("business_date"), to_date(col("created_on"))), "yyyyMMdd").cast("int").alias("date_key"),
            col("item_id").alias("product_key"),
            lit(None).alias("customer_key"),  # Store may not have customer ID
            col("store_id").alias("store_key"),
            lit(2).alias("channel_key"),  # 2 = STORE
            col("transaction_id"),
            col("line_number").cast("int"),
            coalesce(col("business_date"), to_date(col("created_on"))).alias("transaction_date"),
            col("quantity"),
            col("unit_price"),
            (col("quantity") * col("unit_price")).alias("gross_amount"),
            col("discount_amount"),
            col("net_amount"),
            col("tax_amount"),
            (col("net_amount") + col("tax_amount")).alias("total_amount"),
            col("currency_code"),
            when(col("quantity") < 0, True).otherwise(False).alias("is_return"),
            lit("STORE").alias("source_system")
        )
        
        # Union online and store sales
        fact_sales_detail = online_sales.unionByName(store_sales)
        
        # Write to Gold
        gold_table_path = f"{self.gold_path}/fact_sales_detail"
        fact_sales_detail.write.format("delta").mode("overwrite") \
            .partitionBy("date_key") \
            .save(gold_table_path)
        
        logger.info(f"Created Gold fact_sales_detail with {fact_sales_detail.count()} records")
    
    def silver_to_gold_fact_sales_daily_aggregate(self):
        """
        Create Gold fact_sales_daily_aggregate from fact_sales_detail
        Pre-aggregated table for dashboard performance
        """
        logger.info("Processing: Gold → Gold (Daily Aggregate)")
        
        # Read fact_sales_detail
        fact_detail = self.spark.read.format("delta").load(
            f"{self.gold_path}/fact_sales_detail"
        )
        
        # Aggregate by day, channel, product, customer, store
        daily_agg = fact_detail.groupBy(
            "date_key", "channel_key", "product_key", "customer_key", "store_key"
        ).agg(
            _count(col("transaction_id")).alias("transaction_count"),
            _count("*").alias("line_item_count"),
            _sum("quantity").alias("total_quantity"),
            _sum("gross_amount").alias("total_gross_amount"),
            _sum("discount_amount").alias("total_discount_amount"),
            _sum("net_amount").alias("total_net_amount"),
            _sum("tax_amount").alias("total_tax_amount"),
            _sum("total_amount").alias("total_sales_amount"),
            _sum(when(col("is_return"), 1).otherwise(0)).alias("return_count"),
            _sum(when(col("is_return"), col("net_amount")).otherwise(0)).alias("return_amount"),
            countDistinct("customer_key").alias("unique_customer_count")
        )
        
        # Write to Gold
        gold_table_path = f"{self.gold_path}/fact_sales_daily_aggregate"
        daily_agg.write.format("delta").mode("overwrite") \
            .partitionBy("date_key") \
            .save(gold_table_path)
        
        logger.info(f"Created Gold fact_sales_daily_aggregate with {daily_agg.count()} records")
    
    # ============================================================================
    # ORCHESTRATION
    # ============================================================================
    
    def run_full_pipeline(self):
        """
        Execute complete Bronze → Silver → Gold pipeline
        """
        logger.info("=" * 80)
        logger.info("STARTING MEDALLION ARCHITECTURE PIPELINE")
        logger.info("=" * 80)
        
        try:
            # Bronze → Silver
            logger.info("\n[BRONZE → SILVER]")
            self.bronze_to_silver_online_sales_header()
            self.bronze_to_silver_online_sales_line()
            self.bronze_to_silver_store_sales_header()
            self.bronze_to_silver_store_sales_line()
            
            # Silver → Gold
            logger.info("\n[SILVER → GOLD]")
            self.silver_to_gold_fact_sales_detail()
            self.silver_to_gold_fact_sales_daily_aggregate()
            
            logger.info("\n" + "=" * 80)
            logger.info("PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            raise


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main execution function
    Configure paths and run pipeline
    """
    
    # Initialize Spark Session
    spark = SparkSession.builder \
        .appName("Medallion Architecture Pipeline") \
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
        .getOrCreate()
    
    # Configure paths (update these for your environment)
    BRONZE_PATH = "abfss://bronze@<storage_account>.dfs.core.windows.net/sales"
    SILVER_PATH = "abfss://silver@<storage_account>.dfs.core.windows.net/sales"
    GOLD_PATH = "abfss://gold@<storage_account>.dfs.core.windows.net/sales"
    METADATA_PATH = "abfss://metadata@<storage_account>.dfs.core.windows.net/pipeline"
    
    # For local testing, use local paths
    # BRONZE_PATH = "./data/bronze"
    # SILVER_PATH = "./data/silver"
    # GOLD_PATH = "./data/gold"
    # METADATA_PATH = "./data/metadata"
    
    # Initialize pipeline
    pipeline = MedallionPipeline(
        spark=spark,
        bronze_path=BRONZE_PATH,
        silver_path=SILVER_PATH,
        gold_path=GOLD_PATH,
        metadata_path=METADATA_PATH
    )
    
    # Run pipeline
    pipeline.run_full_pipeline()
    
    # Stop Spark session
    spark.stop()


if __name__ == "__main__":
    main()
