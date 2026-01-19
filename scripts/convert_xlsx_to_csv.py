import pandas as pd
import os

# Path to the Excel file
excel_file = "../data/input/Data - BB_Testdata.xlsx"

# Output directory for CSV files
output_dir = "../input_csv"

# Create output directory if it doesn't exist
os.makedirs(output_dir, exist_ok=True)

# Read the Excel file
excel_data = pd.ExcelFile(excel_file)

# Print sheet names
print(f"Found {len(excel_data.sheet_names)} sheets:")
for i, sheet_name in enumerate(excel_data.sheet_names, 1):
    print(f"  {i}. {sheet_name}")

# Convert each sheet to CSV
for sheet_name in excel_data.sheet_names:
    # Read the sheet
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    
    # Create CSV filename (replace spaces and special characters)
    csv_filename = os.path.join(output_dir, f"{sheet_name}.csv")
    
    # Clean data: remove or replace newlines within cells
    for col in df.columns:
        if df[col].dtype == 'object':  # Only process string columns
            # Replace newlines with spaces
            df[col] = df[col].astype(str).str.replace('\n', ' ', regex=False)
            df[col] = df[col].astype(str).str.replace('\r', ' ', regex=False)
            # Replace multiple spaces with single space
            df[col] = df[col].astype(str).str.replace(r'\s+', ' ', regex=True)
            # Trim whitespace
            df[col] = df[col].astype(str).str.strip()
            # Replace 'nan' string back to empty
            df[col] = df[col].replace('nan', '')
    
    # Save to CSV with proper handling
    df.to_csv(
        csv_filename, 
        index=False,
        quoting=1,  # QUOTE_ALL - quote all fields
        doublequote=True,  # Escape quotes by doubling them
        lineterminator='\n'  # Use Unix line endings
    )
    print(f"\nConverted '{sheet_name}' to '{csv_filename}'")
    print(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
    print(f"  ✓ All newline characters removed from cell values")
    print(f"  ✓ CSV properly formatted for import")

print("\n✓ Conversion complete!")
