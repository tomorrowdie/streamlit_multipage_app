import streamlit as st
import pandas as pd
import os
import glob
from datetime import datetime
import io
import base64

# This is a modified version of the original amazon_data_process_h10.py
# with added database storage functionality

def show_page(storage_manager=None):
    st.title('Amazon Data Process H10 / 亞馬遜數據處理 H10')

    # Just one tab now, no need for tabs at all
    show_process_data_section(storage_manager)


def show_process_data_section(storage_manager=None):
    """Combined process for uploading, combining files, updating rankings, and storing in database"""
    st.header("Process Helium Xray Files / 處理 Helium Xray 文件")

    # Data privacy notice in both English and Traditional Chinese
    st.warning("""
    **Data Privacy Notice**:
    We do not store or collect any of your data. All processing happens locally in your browser, and your data remains private.

    **數據隱私聲明**：
    我們不儲存或收集您的任何數據。所有處理都在您的瀏覽器中本地進行，您的數據保持私密。
    """)

    # Clear any previous data processing flags if needed
    if 'data_processed' in st.session_state and st.session_state.get('clear_previous', True):
        del st.session_state['data_processed']
        st.session_state['clear_previous'] = False

    st.info("""
    This section combines multiple Helium Xray CSV files into a single dataset, adds ranking classifications, and stores the data for future analysis.

    本部分將多個 Helium Xray CSV 文件合併為單一數據集，添加排名分類，並儲存數據以供未來分析。
    """)

    # File uploader for multiple files
    uploaded_files = st.file_uploader("Upload Helium Xray CSV files / 上傳 Helium Xray CSV 文件",
                                      type=['csv'],
                                      accept_multiple_files=True,
                                      key="combine_files_uploader")

    if uploaded_files:
        st.write(f"Uploaded {len(uploaded_files)} files / 已上傳 {len(uploaded_files)} 個文件")

        # Display file names
        with st.expander("View uploaded files / 查看已上傳文件"):
            for file in uploaded_files:
                st.write(f"- {file.name}")

        # Process button
        if st.button("Process Files / 處理文件"):
            with st.spinner("Processing files... / 處理文件中..."):
                try:
                    # Step 1: Combine files
                    combined_df, date_str, week_number, file_info = combine_files(uploaded_files)

                    #