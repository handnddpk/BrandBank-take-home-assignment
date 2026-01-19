"""
Data Analysis Script
Analyzes the source data to understand structure and prepare for schema design
"""
import pandas as pd
import json

def analyze_data():
    """Analyze all CSV files and generate data profile"""
    
    print("=" * 80)
    print("DATA ANALYSIS FOR MEDALLION ARCHITECTURE")
    print("=" * 80)
    
    # Analyze SalesTable
    print("\n1. SALESTABLE (Online Sales Header)")
    print("-" * 80)
    df_sales = pd.read_csv('Salestable.csv')
    print(f"Total Records: {len(df_sales)}")
    print(f"Total Columns: {len(df_sales.columns)}")
    
    key_cols = ['Id', 'salesid', 'custaccount', 'invoiceaccount', 'deliverydate', 
                'currencycode', 'salespoolid', 'salesgroup', 'createdon', 'modifiedon', 'SinkModifiedOn']
    available_cols = [c for c in key_cols if c in df_sales.columns]
    print(f"\nKey Columns Available: {available_cols}")
    print("\nSample Data:")
    print(df_sales[available_cols].head(3))
    
    # Analyze SalesLine
    print("\n\n2. SALESLINE (Online Sales Line Items)")
    print("-" * 80)
    df_lines = pd.read_csv('salesline.csv')
    print(f"Total Records: {len(df_lines)}")
    print(f"Total Columns: {len(df_lines.columns)}")
    
    key_cols = ['Id', 'salesid', 'itemid', 'salesprice', 'lineamount', 'salesunit', 
                'createdon', 'modifiedon', 'SinkModifiedOn']
    available_cols = [c for c in key_cols if c in df_lines.columns]
    print(f"\nKey Columns Available: {available_cols}")
    print("\nSample Data:")
    print(df_lines[available_cols].head(3))
    
    # Analyze RetailTransactionTable
    print("\n\n3. RETAILTRANSACTIONTABLE (Store Sales Header)")
    print("-" * 80)
    df_retail = pd.read_csv('retailtransactiontable.csv')
    print(f"Total Records: {len(df_retail)}")
    print(f"Total Columns: {len(df_retail.columns)}")
    
    key_cols = ['Id', 'transactionid', 'channel', 'store', 'terminal', 'businessdate', 
                'currency', 'netamount', 'grossamount', 'createdon', 'modifiedon', 'SinkModifiedOn']
    available_cols = [c for c in key_cols if c in df_retail.columns]
    print(f"\nKey Columns Available: {available_cols}")
    print("\nSample Data:")
    print(df_retail[available_cols].head(3))
    
    # Analyze RetailTransactionSalesTransacti
    print("\n\n4. RETAILTRANSACTIONSALESTRANSACTI (Store Sales Line Items)")
    print("-" * 80)
    df_retail_lines = pd.read_csv('retailtransactionsalestransacti.csv')
    print(f"Total Records: {len(df_retail_lines)}")
    print(f"Total Columns: {len(df_retail_lines.columns)}")
    
    key_cols = ['Id', 'transactionid', 'itemid', 'qty', 'price', 'netamount', 
                'linenum', 'createdon', 'modifiedon', 'SinkModifiedOn']
    available_cols = [c for c in key_cols if c in df_retail_lines.columns]
    print(f"\nKey Columns Available: {available_cols}")
    print("\nSample Data:")
    print(df_retail_lines[available_cols].head(3))
    
    # Data Quality Checks
    print("\n\n5. DATA QUALITY CHECKS")
    print("-" * 80)
    print(f"SalesTable - Unique SalesIds: {df_sales['salesid'].nunique()}")
    print(f"SalesLine - Unique SalesIds: {df_lines['salesid'].nunique()}")
    print(f"SalesLine - Total Line Items: {len(df_lines)}")
    print(f"RetailTransactionTable - Unique TransactionIds: {df_retail['transactionid'].nunique()}")
    print(f"RetailTransactionSalesTransacti - Unique TransactionIds: {df_retail_lines['transactionid'].nunique()}")
    print(f"RetailTransactionSalesTransacti - Total Line Items: {len(df_retail_lines)}")
    
    print("\n" + "=" * 80)
    print("Analysis Complete!")
    print("=" * 80)

if __name__ == "__main__":
    analyze_data()
