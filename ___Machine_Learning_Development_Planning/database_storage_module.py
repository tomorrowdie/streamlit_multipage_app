import pandas as pd
import sqlite3
from datetime import datetime
import os


class DataStorageManager:
    def __init__(self, db_path='amazon_catalog_data.db'):
        """Initialize the data storage manager with database path"""
        self.db_path = db_path
        self.initialize_database()

    def initialize_database(self):
        """Create database and tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create tables for each data type
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asin TEXT,
            product_title TEXT,
            brand TEXT,
            price REAL,
            bsr INTEGER,
            review_count INTEGER,
            rating REAL,
            category TEXT,
            data_type TEXT,  -- 'ads', 'organic', or 'combined'
            week_number INTEGER,
            data_date DATE,
            collection_timestamp TIMESTAMP
        )
        ''')

        # Create a table to store weekly metrics
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS weekly_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            week_number INTEGER,
            data_date DATE,
            metric_name TEXT,
            metric_value REAL,
            data_type TEXT,  -- 'ads', 'organic', or 'combined'
            category TEXT,
            collection_timestamp TIMESTAMP
        )
        ''')

        conn.commit()
        conn.close()

    def store_product_data(self, df, data_type, week_number, data_date=None):
        """
        Store product data in the database

        Parameters:
        - df: DataFrame containing product data
        - data_type: 'ads', 'organic', or 'combined'
        - week_number: Week number of the data
        - data_date: Date of the data collection (defaults to today)
        """
        if data_date is None:
            data_date = datetime.now().strftime('%Y-%m-%d')

        collection_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Prepare data for storage
        # Map DataFrame columns to database columns
        column_mapping = {
            'ASIN': 'asin',
            'Product Details': 'product_title',
            'Brand': 'brand',
            'Price US': 'price',
            'BSR': 'bsr',
            'Review Count': 'review_count',
            'Rating': 'rating'
        }

        # Create a copy of the dataframe with only the columns we need
        storage_df = pd.DataFrame()

        # Map columns from source dataframe to storage dataframe
        for source_col, target_col in column_mapping.items():
            if source_col in df.columns:
                # Clean the data before storing
                if source_col == 'Price US':
                    storage_df[target_col] = pd.to_numeric(
                        df[source_col].astype(str).str.replace('[\$,]', '', regex=True),
                        errors='coerce'
                    )
                elif source_col in ['BSR', 'Review Count']:
                    storage_df[target_col] = pd.to_numeric(
                        df[source_col].astype(str).str.replace(',', ''),
                        errors='coerce'
                    )
                else:
                    storage_df[target_col] = df[source_col]

        # Add metadata columns
        storage_df['data_type'] = data_type
        storage_df['week_number'] = week_number
        storage_df['data_date'] = data_date
        storage_df['collection_timestamp'] = collection_timestamp

        # Extract category if available
        if 'Category' in df.columns:
            storage_df['category'] = df['Category']
        else:
            storage_df['category'] = 'Unknown'

        # Store in database
        conn = sqlite3.connect(self.db_path)
        storage_df.to_sql('product_data', conn, if_exists='append', index=False)
        conn.close()

        return len(storage_df)

    def store_weekly_metrics(self, metrics_dict, data_type, week_number, data_date=None, category='All'):
        """
        Store weekly metrics in the database

        Parameters:
        - metrics_dict: Dictionary of metric names and values
        - data_type: 'ads', 'organic', or 'combined'
        - week_number: Week number of the data
        - data_date: Date of the data collection (defaults to today)
        - category: Category of the metrics (defaults to 'All')
        """
        if data_date is None:
            data_date = datetime.now().strftime('%Y-%m-%d')

        collection_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        for metric_name, metric_value in metrics_dict.items():
            cursor.execute('''
            INSERT INTO weekly_metrics 
            (week_number, data_date, metric_name, metric_value, data_type, category, collection_timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (week_number, data_date, metric_name, metric_value, data_type, category, collection_timestamp))

        conn.commit()
        conn.close()

        return len(metrics_dict)

    def get_historical_data(self, data_type=None, start_week=None, end_week=None,
                            category=None, metrics_only=False):
        """
        Retrieve historical data from the database with optional filters

        Parameters:
        - data_type: 'ads', 'organic', or 'combined' (optional)
        - start_week: Starting week number (optional)
        - end_week: Ending week number (optional)
        - category: Category filter (optional)
        - metrics_only: If True, return only metrics data, otherwise return product data

        Returns:
        - DataFrame containing the requested historical data
        """
        conn = sqlite3.connect(self.db_path)

        # Build the SQL query based on parameters
        if metrics_only:
            query = "SELECT * FROM weekly_metrics WHERE 1=1"
        else:
            query = "SELECT * FROM product_data WHERE 1=1"

        params = []

        if data_type:
            query += " AND data_type = ?"
            params.append(data_type)

        if start_week:
            query += " AND week_number >= ?"
            params.append(start_week)

        if end_week:
            query += " AND week_number <= ?"
            params.append(end_week)

        if category and category != 'All':
            query += " AND category = ?"
            params.append(category)

        # Order by week number and date
        query += " ORDER BY week_number, data_date"

        # Execute query and return results as DataFrame
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        return df

    def calculate_week_over_week_changes(self, metric_name, data_type='combined',
                                         start_week=None, end_week=None, category='All'):
        """
        Calculate week-over-week changes for a specific metric

        Parameters:
        - metric_name: Name of the metric to analyze
        - data_type: 'ads', 'organic', or 'combined'
        - start_week: Starting week number (optional)
        - end_week: Ending week number (optional)
        - category: Category filter (optional)

        Returns:
        - DataFrame containing the metric values and percentage changes
        """
        # Get historical metrics data
        metrics_df = self.get_historical_data(
            data_type=data_type,
            start_week=start_week,
            end_week=end_week,
            category=category,
            metrics_only=True
        )

        # Filter for the specific metric
        metric_data = metrics_df[metrics_df['metric_name'] == metric_name]

        if len(metric_data) <= 1:
            return pd.DataFrame({
                'week_number': [],
                'metric_value': [],
                'previous_value': [],
                'absolute_change': [],
                'percentage_change': []
            })

        # Sort by week number
        metric_data = metric_data.sort_values('week_number')

        # Calculate changes
        result_df = pd.DataFrame({
            'week_number': metric_data['week_number'],
            'data_date': metric_data['data_date'],
            'metric_value': metric_data['metric_value']
        })

        # Add previous values and calculate changes
        result_df['previous_value'] = result_df['metric_value'].shift(1)
        result_df['absolute_change'] = result_df['metric_value'] - result_df['previous_value']
        result_df['percentage_change'] = (result_df['absolute_change'] / result_df['previous_value'] * 100).round(2)

        # Remove first row which has no previous value
        result_df = result_df.dropna()

        return result_df


# Example usage:
if __name__ == "__main__":
    # Initialize storage manager
    storage_manager = DataStorageManager()

    # Example: Store product data
    # storage_manager.store_product_data(df_ads, 'ads', 10, '2025-03-15')
    # storage_manager.store_product_data(df_organic, 'organic', 10, '2025-03-15')
    # storage_manager.store_product_data(df_combined, 'combined', 10, '2025-03-15')

    # Example: Store weekly metrics
    # weekly_metrics = {
    #     'avg_price': 24.95,
    #     'avg_rating': 4.2,
    #     'total_products': 1500,
    #     'ads_percentage': 35.5
    # }
    # storage_manager.store_weekly_metrics(weekly_metrics, 'combined', 10, '2025-03-15')

    # Example: Get historical data
    # historical_data = storage_manager.get_historical_data(data_type='combined', start_week=1, end_week=10)
    # print(historical_data.head())

    # Example: Calculate week-over-week changes
    # wow_changes = storage_manager.calculate_week_over_week_changes('avg_price', data_type='combined')
    # print(wow_changes.head())