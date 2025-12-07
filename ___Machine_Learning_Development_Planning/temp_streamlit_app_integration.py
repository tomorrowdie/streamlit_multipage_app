import streamlit as st
from pathlib import Path
import os
import sqlite3
from datetime import datetime

# Import existing view modules
from views.about_me import show_page as show_about_page
from views.sales_dashboard import show_page as show_sales_dashboard
from views.chatbot import show_page as show_chatbot
from views.qr_generator import show_page as show_qr_generator
from views.amazon_data_process_h10 import show_page as show_data_process
from views.amazon_catalog_insight_h10 import show_page as show_catalog_insight

# Import new modules for time series analysis
from lib.data_storage import DataStorageManager
from views.historical_analysis import show_page as show_historical_analysis
from views.forecasting import show_page as show_forecasting

# Setup
st.set_page_config(
    page_title="Amazon Catalog Insight",
    page_icon="📊",
    layout="wide"
)

# Initialize global configuration
if 'initialized' not in st.session_state:
    # Create necessary directories
    data_dir = Path("data")
    db_dir = data_dir / "db"

    data_dir.mkdir(exist_ok=True)
    db_dir.mkdir(exist_ok=True)

    # Initialize database
    db_path = db_dir / "amazon_catalog_data.db"
    storage_manager = DataStorageManager(str(db_path))

    # Store in session state
    st.session_state['db_path'] = str(db_path)
    st.session_state['storage_manager'] = storage_manager
    st.session_state['initialized'] = True

# Get storage manager from session state
storage_manager = st.session_state['storage_manager']

# Update navigation dictionary to include the new pages
navigation = {
    "Info": ["About Me"],
    "Projects": ["Sales Dashboard", "ChatBot"],
    "Tools": ["QR Generator"],
    "Amazon Catalog": [
        "Data Process H10",
        "Catalog Insight",
        "Historical Analysis",  # New page
        "Forecasting"  # New page
    ]
}

# Create navigation in sidebar with sections
st.sidebar.title("Navigation")

# Initialize selected_page if not in session state
if 'selected_page' not in st.session_state:
    st.session_state.selected_page = "About Me"

# Create sections in sidebar
for section, pages in navigation.items():
    st.sidebar.subheader(section)
    for page in pages:
        # All buttons will have the same style - a clean, consistent look
        if st.sidebar.button(
                page,
                key=page,
                use_container_width=True,
                # Add 'primary' type to the selected button for highlighting
                type="primary" if st.session_state.selected_page == page else "secondary"
        ):
            st.session_state.selected_page = page
            st.rerun()  # Force rerun to update UI immediately

# Display database status in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("Database Status")

# Check if database exists and show stats
if Path(st.session_state['db_path']).exists():
    try:
        conn = sqlite3.connect(st.session_state['db_path'])
        cursor = conn.cursor()

        # Get week count
        cursor.execute("SELECT COUNT(DISTINCT week_number) FROM weekly_metrics")
        week_count = cursor.fetchone()[0]

        # Get product count
        cursor.execute("SELECT COUNT(*) FROM product_data")
        product_count = cursor.fetchone()[0]

        # Get last update time
        cursor.execute("SELECT MAX(collection_timestamp) FROM weekly_metrics")
        last_update = cursor.fetchone()[0]

        conn.close()

        # Display stats
        st.sidebar.metric("Weeks of Data", week_count)
        st.sidebar.metric("Total Products", f"{product_count:,}")
        if last_update:
            st.sidebar.info(f"Last updated: {last_update}")
        else:
            st.sidebar.warning("No data available yet")
    except Exception as e:
        st.sidebar.error(f"Error reading database: {str(e)}")
else:
    st.sidebar.warning("Database not created yet")

# Add data export button to sidebar
if Path(st.session_state['db_path']).exists():
    st.sidebar.markdown("---")
    st.sidebar.subheader("Data Management")

    if st.sidebar.button("Export Database", use_container_width=True):
        with open(st.session_state['db_path'], 'rb') as f:
            db_data = f.read()

        st.sidebar.download_button(
            label="Download Database File",
            data=db_data,
            file_name=f"amazon_catalog_data_{datetime.now().strftime('%Y%m%d')}.db",
            mime="application/octet-stream",
            use_container_width=True
        )

# Page routing based on selection
if st.session_state.selected_page == "About Me":
    show_about_page()
elif st.session_state.selected_page == "Sales Dashboard":
    show_sales_dashboard()
elif st.session_state.selected_page == "ChatBot":
    show_chatbot()
elif st.session_state.selected_page == "QR Generator":
    show_qr_generator()
elif st.session_state.selected_page == "Data Process H10":
    # Show data process page with storage manager
    show_data_process(storage_manager=storage_manager)
elif st.session_state.selected_page == "Catalog Insight":
    # Show catalog insight page with storage manager
    show_catalog_insight(storage_manager=storage_manager)
elif st.session_state.selected_page == "Historical Analysis":
    # Show historical analysis page
    show_historical_analysis(storage_manager)
elif st.session_state.selected_page == "Forecasting":
    # Show forecasting page
    show_forecasting(storage_manager)