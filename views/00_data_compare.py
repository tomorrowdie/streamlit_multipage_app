import pandas as pd
import os
from pathlib import Path


def load_customer_export_csv(file_path):
    """Load the customer export CSV file and extract Email and Total Spent columns"""
    try:
        df = pd.read_csv(file_path)
        print(f"✓ Loaded customer export CSV: {len(df)} rows")

        # Check if required columns exist
        if 'Email' not in df.columns or 'Total Spent' not in df.columns:
            print("Available columns:", df.columns.tolist())
            raise ValueError("Required columns 'Email' and 'Total Spent' not found in CSV")

        # Extract and clean the data
        customer_data = df[['Email', 'Total Spent']].copy()
        customer_data['Email'] = customer_data['Email'].str.strip().str.lower()
        customer_data['Total Spent'] = pd.to_numeric(customer_data['Total Spent'], errors='coerce')

        # Remove rows with missing emails
        customer_data = customer_data.dropna(subset=['Email'])
        customer_data = customer_data[customer_data['Email'] != '']

        print(f"✓ Processed customer data: {len(customer_data)} valid records")
        return customer_data

    except Exception as e:
        print(f"✗ Error loading customer export CSV: {e}")
        return None


def load_smile_excel(file_path):
    """Load the AN Smile Excel file and extract Email and Points Balance columns"""
    try:
        df = pd.read_excel(file_path)
        print(f"✓ Loaded AN Smile Excel: {len(df)} rows")

        # Check if required columns exist
        if 'Email' not in df.columns or 'Points Balance' not in df.columns:
            print("Available columns:", df.columns.tolist())
            raise ValueError("Required columns 'Email' and 'Points Balance' not found in Excel")

        # Extract and clean the data
        smile_data = df[['Email', 'Points Balance']].copy()
        smile_data['Email'] = smile_data['Email'].str.strip().str.lower()
        smile_data['Points Balance'] = pd.to_numeric(smile_data['Points Balance'], errors='coerce')

        # Remove rows with missing emails
        smile_data = smile_data.dropna(subset=['Email'])
        smile_data = smile_data[smile_data['Email'] != '']

        print(f"✓ Processed smile data: {len(smile_data)} valid records")
        return smile_data

    except Exception as e:
        print(f"✗ Error loading AN Smile Excel: {e}")
        return None


def merge_and_analyze(customer_data, smile_data, output_file='merged_customer_analysis.csv'):
    """Merge the two datasets and perform analysis"""
    try:
        # Merge the datasets on Email
        merged_data = pd.merge(customer_data, smile_data, on='Email', how='outer', indicator=True)

        print(f"\n📊 MERGE RESULTS:")
        print(f"Total unique customers: {len(merged_data)}")
        print(f"Customers in both systems: {len(merged_data[merged_data['_merge'] == 'both'])}")
        print(f"Only in customer export: {len(merged_data[merged_data['_merge'] == 'left_only'])}")
        print(f"Only in AN Smile: {len(merged_data[merged_data['_merge'] == 'right_only'])}")

        # Clean up the merge indicator for better readability
        merged_data['Data Source'] = merged_data['_merge'].map({
            'both': 'Both Systems',
            'left_only': 'Customer Export Only',
            'right_only': 'AN Smile Only'
        })
        merged_data = merged_data.drop('_merge', axis=1)

        # Fill NaN values for better display
        merged_data['Total Spent'] = merged_data['Total Spent'].fillna(0)
        merged_data['Points Balance'] = merged_data['Points Balance'].fillna(0)

        # Sort by Total Spent (descending) to see top spenders first
        merged_data = merged_data.sort_values('Total Spent', ascending=False)

        # Save to CSV
        merged_data.to_csv(output_file, index=False)
        print(f"✓ Merged data saved to: {output_file}")

        return merged_data

    except Exception as e:
        print(f"✗ Error merging data: {e}")
        return None


def generate_insights(merged_data):
    """Generate key insights from the merged data"""
    if merged_data is None or len(merged_data) == 0:
        return

    print(f"\n🔍 KEY INSIGHTS:")
    print("=" * 50)

    # Filter customers who exist in both systems
    both_systems = merged_data[merged_data['Data Source'] == 'Both Systems'].copy()

    if len(both_systems) > 0:
        print(f"\n📈 TOP 10 SPENDERS WITH POINTS:")
        top_spenders = both_systems.head(10)
        for idx, row in top_spenders.iterrows():
            print(f"  {row['Email']:<30} | Spent: ${row['Total Spent']:8.2f} | Points: {row['Points Balance']:6.0f}")

        # Calculate points per dollar ratio
        both_systems['Points per Dollar'] = both_systems['Points Balance'] / both_systems['Total Spent'].replace(0, 1)

        print(f"\n📊 SUMMARY STATISTICS (Customers in Both Systems):")
        print(f"  Total customers: {len(both_systems)}")
        print(f"  Average spending: ${both_systems['Total Spent'].mean():.2f}")
        print(f"  Average points: {both_systems['Points Balance'].mean():.0f}")
        print(f"  Total spending: ${both_systems['Total Spent'].sum():.2f}")
        print(f"  Total points distributed: {both_systems['Points Balance'].sum():.0f}")

        # Find potential issues
        high_spend_low_points = both_systems[
            (both_systems['Total Spent'] > both_systems['Total Spent'].quantile(0.75)) &
            (both_systems['Points Balance'] < both_systems['Points Balance'].median())
            ]

        if len(high_spend_low_points) > 0:
            print(f"\n⚠️  HIGH SPENDERS WITH LOW POINTS ({len(high_spend_low_points)} customers):")
            for idx, row in high_spend_low_points.head(5).iterrows():
                print(
                    f"  {row['Email']:<30} | Spent: ${row['Total Spent']:8.2f} | Points: {row['Points Balance']:6.0f}")

    # Show customers only in one system
    customer_only = merged_data[merged_data['Data Source'] == 'Customer Export Only']
    smile_only = merged_data[merged_data['Data Source'] == 'AN Smile Only']

    if len(customer_only) > 0:
        print(f"\n📋 TOP SPENDERS NOT IN LOYALTY PROGRAM ({len(customer_only)} total):")
        top_customer_only = customer_only.head(5)
        for idx, row in top_customer_only.iterrows():
            print(f"  {row['Email']:<30} | Spent: ${row['Total Spent']:8.2f}")

    if len(smile_only) > 0:
        print(f"\n🎯 LOYALTY MEMBERS WITHOUT PURCHASES ({len(smile_only)} total):")
        top_smile_only = smile_only.head(5)
        for idx, row in top_smile_only.iterrows():
            print(f"  {row['Email']:<30} | Points: {row['Points Balance']:6.0f}")


def main():
    """Main function to run the analysis"""
    print("🚀 Customer Spending vs Points Analyzer")
    print("=" * 50)

    # File paths - pointing to your Marketing folder
    customer_csv_path = r"C:\Users\john\PycharmProjects\PythonProject\Marketing\customers_export.csv"
    smile_excel_path = r"C:\Users\john\PycharmProjects\PythonProject\Marketing\AN Smile CRM Record.xlsx"

    print(f"\n📁 Looking for files:")
    print(f"  Customer CSV: {customer_csv_path}")
    print(f"  AN Smile Excel: {smile_excel_path}")

    # Check if files exist
    if not os.path.exists(customer_csv_path):
        print(f"✗ Customer CSV file not found: {customer_csv_path}")
        print(f"Please update the file path in the code or place the file in the same directory as this script.")
        return

    if not os.path.exists(smile_excel_path):
        print(f"✗ AN Smile Excel file not found: {smile_excel_path}")
        print(f"Please update the file path in the code or place the file in the same directory as this script.")
        return

    # Load the data
    print(f"\n📊 Loading data...")
    customer_data = load_customer_export_csv(customer_csv_path)
    smile_data = load_smile_excel(smile_excel_path)

    if customer_data is None or smile_data is None:
        print("✗ Failed to load one or both files. Please check the file formats and column names.")
        return

    # Merge and analyze
    print(f"\n🔄 Merging data...")
    merged_data = merge_and_analyze(customer_data, smile_data)

    if merged_data is not None:
        generate_insights(merged_data)
        print(f"\n✅ Analysis complete! Check 'merged_customer_analysis.csv' for full results.")
    else:
        print("✗ Analysis failed.")


if __name__ == "__main__":
    main()