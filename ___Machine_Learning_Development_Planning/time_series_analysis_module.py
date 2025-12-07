import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta


def show_historical_analysis_page(storage_manager):
    """
    Display historical analysis page with time series visualizations

    Parameters:
    - storage_manager: Instance of DataStorageManager for retrieving data
    """
    st.title("Historical Amazon Catalog Analysis")
    st.write("Analyze trends over time based on weekly data")

    # Get available data ranges
    available_weeks = get_available_weeks(storage_manager)

    if not available_weeks:
        st.warning("No historical data available yet. Process at least two weeks of data to see trends.")
        return

    # Sidebar filters
    st.sidebar.header("Data Filters")

    # Date range selection
    min_week = min(available_weeks)
    max_week = max(available_weeks)

    selected_range = st.sidebar.slider(
        "Select Week Range",
        min_value=min_week,
        max_value=max_week,
        value=(min_week, max_week),
        step=1
    )

    # Data type selection
    data_type = st.sidebar.radio(
        "Select Data Type",
        options=["Combined", "Ads", "Organic"],
        index=0
    )

    # Get available categories
    categories = get_available_categories(storage_manager)
    selected_category = st.sidebar.selectbox(
        "Select Category",
        options=["All"] + categories,
        index=0
    )

    # Normalize lowercase data type to match database
    data_type_lower = data_type.lower()

    # Retrieve historical metrics
    metrics_data = storage_manager.get_historical_data(
        data_type=data_type_lower,
        start_week=selected_range[0],
        end_week=selected_range[1],
        category=selected_category,
        metrics_only=True
    )

    if metrics_data.empty:
        st.info(f"No data available for the selected filters.")
        return

    # Get unique metrics
    unique_metrics = metrics_data['metric_name'].unique()

    # Display overview metrics
    st.subheader("Historical Trends Overview")
    st.write(f"Showing data for weeks {selected_range[0]} to {selected_range[1]}")

    # Create tabs for different analysis views
    tab1, tab2, tab3 = st.tabs(["Key Metrics Trends", "Week-over-Week Changes", "Category Distribution"])

    with tab1:
        display_key_metrics_trends(storage_manager, unique_metrics, data_type_lower, selected_range, selected_category)

    with tab2:
        display_week_over_week_changes(storage_manager, unique_metrics, data_type_lower, selected_range,
                                       selected_category)

    with tab3:
        display_category_distribution_over_time(storage_manager, data_type_lower, selected_range)


def get_available_weeks(storage_manager):
    """Get list of available week numbers in the database"""
    conn = storage_manager._DataStorageManager__get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT week_number FROM weekly_metrics ORDER BY week_number")
    weeks = [row[0] for row in cursor.fetchall()]

    conn.close()
    return weeks


def get_available_categories(storage_manager):
    """Get list of available categories in the database"""
    conn = storage_manager._DataStorageManager__get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT category FROM weekly_metrics WHERE category != 'All' ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]

    conn.close()
    return categories


def display_key_metrics_trends(storage_manager, metrics, data_type, week_range, category):
    """Display trends for selected key metrics"""
    st.write("### Key Metrics Trends")

    # Select metrics to display
    default_metrics = ['avg_price', 'total_products', 'avg_rating', 'ads_percentage']
    available_metrics = [m for m in default_metrics if m in metrics]

    if not available_metrics:
        available_metrics = list(metrics)[:4] if len(metrics) > 0 else []

    selected_metrics = st.multiselect(
        "Select metrics to display",
        options=metrics,
        default=available_metrics
    )

    if not selected_metrics:
        st.info("Please select at least one metric to display")
        return

    # Create a subplot for each selected metric
    fig = make_subplots(
        rows=len(selected_metrics),
        cols=1,
        subplot_titles=[m.replace('_', ' ').title() for m in selected_metrics],
        vertical_spacing=0.1
    )

    # Colors for different metrics
    colors = px.colors.qualitative.Plotly

    for i, metric in enumerate(selected_metrics):
        # Get data for this metric
        metric_changes = storage_manager.calculate_week_over_week_changes(
            metric,
            data_type=data_type,
            start_week=week_range[0],
            end_week=week_range[1],
            category=category
        )

        if metric_changes.empty:
            continue

        # Add line plot for this metric
        fig.add_trace(
            go.Scatter(
                x=metric_changes['week_number'],
                y=metric_changes['metric_value'],
                mode='lines+markers',
                name=metric.replace('_', ' ').title(),
                line=dict(color=colors[i % len(colors)], width=2),
                hovertemplate='Week %{x}<br>Value: %{y:.2f}'
            ),
            row=i + 1,
            col=1
        )

        # Update Y axis title
        fig.update_yaxes(title_text=metric.replace('_', ' ').title(), row=i + 1, col=1)

    # Update layout
    fig.update_layout(
        height=300 * len(selected_metrics),
        showlegend=False,
        title_text=f"Metric Trends Over Time ({data_type.title()} Data)"
    )

    # Update X axis title only for the last subplot
    fig.update_xaxes(title_text="Week Number", row=len(selected_metrics), col=1)

    st.plotly_chart(fig, use_container_width=True)


def display_week_over_week_changes(storage_manager, metrics, data_type, week_range, category):
    """Display week-over-week changes for selected metrics"""
    st.write("### Week-over-Week Changes")

    # Select metric for detailed analysis
    selected_metric = st.selectbox(
        "Select metric for week-over-week analysis",
        options=metrics,
        index=0 if len(metrics) > 0 else None
    )

    if not selected_metric:
        st.info("No metrics available for analysis")
        return

    # Get week-over-week changes for the selected metric
    wow_changes = storage_manager.calculate_week_over_week_changes(
        selected_metric,
        data_type=data_type,
        start_week=week_range[0],
        end_week=week_range[1],
        category=category
    )

    if wow_changes.empty:
        st.info("Not enough data to calculate week-over-week changes")
        return

    # Display as a table
    st.write("#### Week-over-Week Changes for " + selected_metric.replace('_', ' ').title())

    # Format the table for display
    display_df = wow_changes.copy()
    display_df['week_number'] = display_df['week_number'].astype(int)
    display_df['metric_value'] = display_df['metric_value'].round(2)
    display_df['previous_value'] = display_df['previous_value'].round(2)
    display_df['absolute_change'] = display_df['absolute_change'].round(2)
    display_df['percentage_change'] = display_df['percentage_change'].astype(str) + '%'

    # Rename columns for better display
    display_df.columns = ['Week', 'Date', 'Value', 'Previous Week', 'Change', 'Change %']

    st.dataframe(display_df, use_container_width=True)

    # Create visualization of changes
    fig = go.Figure()

    # Add bar chart for percentage changes
    fig.add_trace(
        go.Bar(
            x=wow_changes['week_number'],
            y=wow_changes['percentage_change'],
            name='Percentage Change',
            marker_color=[
                'red' if x < 0 else 'green' for x in wow_changes['percentage_change']
            ],
            text=wow_changes['percentage_change'].round(1).astype(str) + '%',
            textposition='outside'
        )
    )

    # Add line for actual values
    fig.add_trace(
        go.Scatter(
            x=wow_changes['week_number'],
            y=wow_changes['metric_value'],
            mode='lines+markers',
            name='Actual Value',
            line=dict(color='blue', width=2),
            yaxis='y2'
        )
    )

    # Update layout with secondary Y axis
    fig.update_layout(
        title_text=f"{selected_metric.replace('_', ' ').title()} - Weekly Changes",
        xaxis_title='Week Number',
        yaxis=dict(
            title='Percent Change (%)',
            titlefont=dict(color='#1f77b4'),
            tickfont=dict(color='#1f77b4')
        ),
        yaxis2=dict(
            title=selected_metric.replace('_', ' ').title(),
            titlefont=dict(color='#ff7f0e'),
            tickfont=dict(color='#ff7f0e'),
            anchor='x',
            overlaying='y',
            side='right'
        ),
        barmode='group',
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)


def display_category_distribution_over_time(storage_manager, data_type, week_range):
    """Display category distribution trends over time"""
    st.write("### Category Distribution Over Time")

    # Get category distribution data by week
    # This would require a custom query or method in the storage manager
    # For now, we'll create a simulated example

    conn = storage_manager._DataStorageManager__get_connection()

    query = """
    SELECT 
        week_number,
        category,
        SUM(metric_value) as total
    FROM weekly_metrics
    WHERE 
        metric_name = 'total_products'
        AND data_type = ?
        AND week_number BETWEEN ? AND ?
        AND category != 'All'
    GROUP BY week_number, category
    ORDER BY week_number, category
    """

    category_data = pd.read_sql_query(
        query,
        conn,
        params=[data_type, week_range[0], week_range[1]]
    )

    conn.close()

    if category_data.empty:
        st.info("No category distribution data available for the selected filters")
        return

    # Calculate percentage distribution per week
    category_data['week_total'] = category_data.groupby('week_number')['total'].transform('sum')
    category_data['percentage'] = (category_data['total'] / category_data['week_total'] * 100).round(1)

    # Create visualization
    fig = px.area(
        category_data,
        x='week_number',
        y='percentage',
        color='category',
        title='Category Distribution by Week (%)',
        labels={
            'week_number': 'Week Number',
            'percentage': 'Percentage (%)',
            'category': 'Category'
        }
    )

    fig.update_layout(height=500)

    st.plotly_chart(fig, use_container_width=True)

    # Show top categories table for the most recent week
    latest_week = category_data['week_number'].max()
    latest_data = category_data[category_data['week_number'] == latest_week]

    if not latest_data.empty:
        st.write(f"#### Top Categories for Week {latest_week}")

        top_categories = latest_data.sort_values('percentage', ascending=False).head(5)
        top_categories = top_categories[['category', 'total', 'percentage']]
        top_categories.columns = ['Category', 'Products', 'Percentage (%)']

        st.dataframe(top_categories, use_container_width=True)