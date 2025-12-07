import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from prophet import Prophet
from sklearn.metrics import mean_absolute_error, mean_squared_error
import math


def show_forecasting_page(storage_manager):
    """
    Display forecasting page with machine learning predictions

    Parameters:
    - storage_manager: Instance of DataStorageManager for retrieving data
    """
    st.title("Amazon Catalog Forecasting")
    st.write("Predict future trends based on historical data")

    # Get available data ranges
    available_weeks = get_available_weeks(storage_manager)

    if not available_weeks or len(available_weeks) < 4:
        st.warning("Not enough historical data available for forecasting. Process at least 4 weeks of data.")
        return

    # Sidebar filters
    st.sidebar.header("Forecasting Options")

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

    # Get available metrics
    metrics = get_available_metrics(storage_manager, data_type.lower(), selected_category)

    if not metrics:
        st.warning("No metrics available for the selected filters.")
        return

    # Select metric for forecasting
    selected_metric = st.sidebar.selectbox(
        "Select Metric to Forecast",
        options=metrics,
        index=0 if len(metrics) > 0 else None
    )

    # Number of weeks to forecast
    forecast_weeks = st.sidebar.slider(
        "Weeks to Forecast",
        min_value=1,
        max_value=12,
        value=4,
        step=1
    )

    # Choose forecasting model
    forecast_model = st.sidebar.selectbox(
        "Forecasting Model",
        options=["Simple Exponential Smoothing", "Prophet"],
        index=0
    )

    # Start forecasting when user clicks button
    if st.sidebar.button("Generate Forecast"):
        # Get historical data for the selected metric
        metric_data = get_metric_history(
            storage_manager,
            selected_metric,
            data_type.lower(),
            selected_category
        )

        if metric_data.empty or len(metric_data) < 4:
            st.error("Not enough data points for forecasting. Need at least 4 weeks of data.")
            return

        # Display data exploration
        st.subheader("Data Exploration")

        # Format the historical data for display
        display_df = metric_data[['week_number', 'data_date', 'metric_value']].copy()
        display_df.columns = ['Week', 'Date', selected_metric.replace('_', ' ').title()]

        st.write("### Historical Data for " + selected_metric.replace('_', ' ').title())
        st.dataframe(display_df, use_container_width=True)

        # Plot historical data
        fig = px.line(
            metric_data,
            x='week_number',
            y='metric_value',
            markers=True,
            title=f"Historical Data for {selected_metric.replace('_', ' ').title()}",
            labels={
                'week_number': 'Week Number',
                'metric_value': selected_metric.replace('_', ' ').title()
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        # Time Series Decomposition
        if len(metric_data) >= 6:  # Need enough data for decomposition
            st.write("### Time Series Decomposition")

            # Set week_number as index for decomposition
            ts_data = metric_data.set_index('week_number')['metric_value']

            try:
                # Perform decomposition
                decomposition = seasonal_decompose(
                    ts_data,
                    model='multiplicative',
                    period=min(4, len(ts_data) // 2)  # Use reasonable period based on data length
                )

                # Create subplots for decomposition components
                fig = make_subplots(
                    rows=4,
                    cols=1,
                    subplot_titles=["Observed", "Trend", "Seasonal", "Residual"],
                    vertical_spacing=0.1
                )

                # Add traces for each component
                fig.add_trace(
                    go.Scatter(x=ts_data.index, y=decomposition.seasonal.values, mode='lines', name='Seasonal'),
                    row=3, col=1
                )

                fig.add_trace(
                    go.Scatter(x=ts_data.index, y=decomposition.resid.values, mode='lines', name='Residual'),
                    row=4, col=1
                )

                # Update layout
                fig.update_layout(
                    height=800,
                    showlegend=False,
                    title_text="Time Series Decomposition"
                )

                st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                st.warning(f"Could not perform time series decomposition: {str(e)}")

        # Generate forecast based on selected model
        st.subheader("Forecast Results")

        if forecast_model == "Simple Exponential Smoothing":
            forecast_data = forecast_exponential_smoothing(
                metric_data,
                forecast_weeks
            )
        else:  # Prophet
            forecast_data = forecast_prophet(
                metric_data,
                forecast_weeks
            )

        # Display forecast results
        if forecast_data is not None:
            # Plot forecast
            plot_forecast(metric_data, forecast_data, selected_metric)

            # Display forecast table
            display_forecast_table(forecast_data, selected_metric)

            # Show forecast evaluation metrics if we have enough data
            if len(metric_data) >= 8:
                display_forecast_evaluation(
                    metric_data,
                    forecast_model,
                    selected_metric
                )


def get_available_weeks(storage_manager):
    """Get list of available week numbers in the database"""
    conn = sqlite3.connect(storage_manager.db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT week_number FROM weekly_metrics ORDER BY week_number")
    weeks = [row[0] for row in cursor.fetchall()]

    conn.close()
    return weeks


def get_available_categories(storage_manager):
    """Get list of available categories in the database"""
    conn = sqlite3.connect(storage_manager.db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT category FROM weekly_metrics WHERE category != 'All' ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]

    conn.close()
    return categories


def get_available_metrics(storage_manager, data_type, category):
    """Get list of available metrics for the selected data type and category"""
    conn = sqlite3.connect(storage_manager.db_path)
    cursor = conn.cursor()

    query = """
    SELECT DISTINCT metric_name 
    FROM weekly_metrics 
    WHERE data_type = ? 
    """
    params = [data_type]

    if category != "All":
        query += " AND category = ?"
        params.append(category)

    cursor.execute(query, params)
    metrics = [row[0] for row in cursor.fetchall()]

    conn.close()
    return metrics


def get_metric_history(storage_manager, metric_name, data_type, category):
    """Get historical data for a specific metric"""
    conn = sqlite3.connect(storage_manager.db_path)

    query = """
    SELECT week_number, data_date, metric_value, collection_timestamp
    FROM weekly_metrics
    WHERE 
        metric_name = ? 
        AND data_type = ?
    """
    params = [metric_name, data_type]

    if category != "All":
        query += " AND category = ?"
        params.append(category)
    else:
        query += " AND category = 'All'"

    query += " ORDER BY week_number"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    # Convert date strings to datetime objects
    if 'data_date' in df.columns:
        df['data_date'] = pd.to_datetime(df['data_date'])

    return df


def forecast_exponential_smoothing(data, forecast_periods):
    """
    Generate forecast using Simple Exponential Smoothing

    Parameters:
    - data: DataFrame with historical data
    - forecast_periods: Number of periods to forecast

    Returns:
    - DataFrame with forecast results
    """
    try:
        # Extract time series data
        ts_data = data['metric_value'].values

        # Fit Exponential Smoothing model
        model = ExponentialSmoothing(
            ts_data,
            trend='add',
            seasonal=None,
            seasonal_periods=None
        ).fit()

        # Generate forecast
        forecast = model.forecast(forecast_periods)

        # Create forecast dataframe
        last_week = data['week_number'].max()
        forecast_weeks = range(last_week + 1, last_week + forecast_periods + 1)

        forecast_df = pd.DataFrame({
            'week_number': forecast_weeks,
            'forecast': forecast,
            'lower_bound': forecast * 0.9,  # Simple 90% confidence interval
            'upper_bound': forecast * 1.1
        })

        return forecast_df

    except Exception as e:
        st.error(f"Error generating exponential smoothing forecast: {str(e)}")
        return None


def forecast_prophet(data, forecast_periods):
    """
    Generate forecast using Facebook Prophet

    Parameters:
    - data: DataFrame with historical data
    - forecast_periods: Number of periods to forecast

    Returns:
    - DataFrame with forecast results
    """
    try:
        # Prepare data for Prophet (needs 'ds' and 'y' columns)
        prophet_data = pd.DataFrame({
            'ds': data['data_date'],  # If using actual dates
            'y': data['metric_value']
        })

        # If dates are not available, use week numbers
        if prophet_data['ds'].isnull().any():
            # Create artificial dates from week numbers
            prophet_data['ds'] = pd.to_datetime('2023-01-01') + pd.to_timedelta(prophet_data.index * 7, unit='D')

        # Initialize and fit Prophet model
        model = Prophet(
            interval_width=0.9,  # 90% confidence interval
            yearly_seasonality=False,
            weekly_seasonality=False,
            daily_seasonality=False
        )

        # Add weekly seasonality if we have enough data points
        if len(data) >= 8:
            model.add_seasonality(name='weekly', period=4, fourier_order=1)

        model.fit(prophet_data)

        # Create future dataframe for prediction
        future = model.make_future_dataframe(periods=forecast_periods, freq='W')

        # Generate forecast
        forecast = model.predict(future)

        # Extract only the forecasted periods
        forecast_result = forecast.tail(forecast_periods)

        # Convert to desired format
        last_week = data['week_number'].max()
        forecast_weeks = range(last_week + 1, last_week + forecast_periods + 1)

        forecast_df = pd.DataFrame({
            'week_number': forecast_weeks,
            'forecast': forecast_result['yhat'].values,
            'lower_bound': forecast_result['yhat_lower'].values,
            'upper_bound': forecast_result['yhat_upper'].values
        })

        return forecast_df

    except Exception as e:
        st.error(f"Error generating Prophet forecast: {str(e)}")
        return None


def plot_forecast(historical_data, forecast_data, metric_name):
    """
    Plot historical data with forecast

    Parameters:
    - historical_data: DataFrame with historical data
    - forecast_data: DataFrame with forecast results
    - metric_name: Name of the metric being forecasted
    """
    # Create figure
    fig = go.Figure()

    # Add historical data
    fig.add_trace(
        go.Scatter(
            x=historical_data['week_number'],
            y=historical_data['metric_value'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='blue'),
            marker=dict(size=8)
        )
    )

    # Add forecast
    fig.add_trace(
        go.Scatter(
            x=forecast_data['week_number'],
            y=forecast_data['forecast'],
            mode='lines+markers',
            name='Forecast',
            line=dict(color='red', dash='dash'),
            marker=dict(size=8)
        )
    )

    # Add confidence interval
    fig.add_trace(
        go.Scatter(
            x=list(forecast_data['week_number']) + list(forecast_data['week_number'])[::-1],
            y=list(forecast_data['upper_bound']) + list(forecast_data['lower_bound'])[::-1],
            fill='toself',
            fillcolor='rgba(255,0,0,0.2)',
            line=dict(color='rgba(255,0,0,0)'),
            hoverinfo="skip",
            showlegend=False
        )
    )

    # Update layout
    fig.update_layout(
        title=f"Forecast for {metric_name.replace('_', ' ').title()}",
        xaxis_title='Week Number',
        yaxis_title=metric_name.replace('_', ' ').title(),
        height=500,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    # Add vertical line separating historical data from forecast
    fig.add_vline(
        x=historical_data['week_number'].max(),
        line_width=2,
        line_dash="dash",
        line_color="gray",
        annotation_text="Forecast Start",
        annotation_position="top right"
    )

    st.plotly_chart(fig, use_container_width=True)


def display_forecast_table(forecast_data, metric_name):
    """
    Display a table with forecast results

    Parameters:
    - forecast_data: DataFrame with forecast results
    - metric_name: Name of the metric being forecasted
    """
    # Create a copy for display purposes
    display_df = forecast_data.copy()

    # Format columns
    display_df['forecast'] = display_df['forecast'].round(2)
    display_df['lower_bound'] = display_df['lower_bound'].round(2)
    display_df['upper_bound'] = display_df['upper_bound'].round(2)

    # Rename columns
    display_df.columns = [
        'Week',
        metric_name.replace('_', ' ').title(),
        '90% Lower Bound',
        '90% Upper Bound'
    ]

    st.write("### Forecast Values")
    st.dataframe(display_df, use_container_width=True)


def display_forecast_evaluation(data, model_name, metric_name):
    """
    Display forecast evaluation using hold-out validation

    Parameters:
    - data: DataFrame with historical data
    - model_name: Name of the forecasting model
    - metric_name: Name of the metric being forecasted
    """
    try:
        if len(data) < 8:
            return

        st.write("### Forecast Model Evaluation")
        st.write("Evaluating model performance using the most recent historical data")

        # Use 75% of data for training, 25% for testing
        train_size = int(len(data) * 0.75)
        train_data = data.iloc[:train_size]
        test_data = data.iloc[train_size:]

        test_periods = len(test_data)

        # Generate forecast using training data
        if model_name == "Simple Exponential Smoothing":
            forecast_data = forecast_exponential_smoothing(
                train_data,
                test_periods
            )
        else:  # Prophet
            forecast_data = forecast_prophet(
                train_data,
                test_periods
            )

        if forecast_data is None:
            return

        # Compare forecast with actual values
        actual_values = test_data['metric_value'].values
        forecast_values = forecast_data['forecast'].values

        # Calculate error metrics
        mae = mean_absolute_error(actual_values, forecast_values)
        rmse = math.sqrt(mean_squared_error(actual_values, forecast_values))
        mape = np.mean(np.abs((actual_values - forecast_values) / actual_values)) * 100

        # Display metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Mean Absolute Error (MAE)", f"{mae:.2f}")

        with col2:
            st.metric("Root Mean Square Error (RMSE)", f"{rmse:.2f}")

        with col3:
            st.metric("Mean Absolute Percentage Error (MAPE)", f"{mape:.2f}%")

        # Plot comparison
        fig = go.Figure()

        # Add actual values
        fig.add_trace(
            go.Scatter(
                x=test_data['week_number'],
                y=test_data['metric_value'],
                mode='lines+markers',
                name='Actual',
                line=dict(color='blue'),
                marker=dict(size=8)
            )
        )

        # Add forecast values
        fig.add_trace(
            go.Scatter(
                x=forecast_data['week_number'],
                y=forecast_data['forecast'],
                mode='lines+markers',
                name='Forecast',
                line=dict(color='red', dash='dash'),
                marker=dict(size=8)
            )
        )

        # Update layout
        fig.update_layout(
            title="Forecast Evaluation: Predicted vs Actual",
            xaxis_title='Week Number',
            yaxis_title=metric_name.replace('_', ' ').title(),
            height=400,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.warning(f"Could not evaluate forecast model: {str(e)}")


# Helper function to create subplots
def make_subplots(rows, cols, subplot_titles, vertical_spacing=0.08):
    """Create a figure with subplots"""
    fig = go.Figure()

    # Calculate heights for each subplot
    heights = [1 / rows] * rows

    # Create subplot grid
    fig = go.Figure(
        layout=dict(
            grid_template_rows=" ".join([f"{h}fr" for h in heights]),
            grid_template_columns="1fr",
            grid_template_areas=[f"[area{i + 1}]" for i in range(rows)],
            grid_roworder="top to bottom",
            grid_column_gap=0,
            grid_row_gap=vertical_spacing,
            height=200 * rows,
            showlegend=False
        )
    )

    # Add subplot titles
    for i, title in enumerate(subplot_titles):
        fig.add_annotation(
            x=0,
            y=1 - (i * (1 + vertical_spacing) / rows),
            xref="paper",
            yref="paper",
            text=title,
            showarrow=False,
            font=dict(size=14),
            xanchor="left",
            yanchor="bottom"
        )

    return fig.Scatter(x=ts_data.index, y=ts_data.values, mode='lines+markers', name='Observed'),
    row = 1, col = 1

)

fig.add_trace(
go.Scatter(x=ts_data.index, y=decomposition.trend.values, mode='lines', name='Trend'),
row = 2, col = 1
)

fig.add_trace(
go