import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
from stock_functions import (
    get_stock_data, 
    get_historical_data, 
    get_multiple_stocks_data,
    get_company_info, 
    get_key_metrics, 
    create_price_chart,
    create_volume_chart, 
    calculate_moving_averages,
    create_moving_averages_chart, 
    calculate_rsi, 
    create_rsi_chart,
    get_popular_tickers, 
    format_large_number,
    get_company_financials,
    create_candlestick_chart,
    calculate_bollinger_bands,
    create_bollinger_bands_chart
)

# Set page configuration
st.set_page_config(
    page_title="StockInsight: Financial Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Add custom styling using Streamlit's built-in features
st.markdown("""
    <style>
    .stApp {
        max-width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# App title and description
st.title("📈 StockInsight")
st.markdown("### Real-time Stock Analysis Dashboard")
st.markdown("Analyze stocks with real-time data from Yahoo Finance")

# Sidebar for user inputs
st.sidebar.title("Stock Selection")

# Option to select popular stocks or enter custom ticker
selection_method = st.sidebar.radio(
    "Select a stock",
    ["Popular Stocks", "Custom Ticker"]
)

if selection_method == "Popular Stocks":
    popular_tickers = get_popular_tickers()
    selected_ticker = st.sidebar.selectbox(
        "Choose a popular stock",
        popular_tickers,
        index=0,
        format_func=lambda x: f"{x}"
    )
else:
    selected_ticker = st.sidebar.text_input(
        "Enter a stock ticker (e.g., AAPL, MSFT, TSLA)",
        value="AAPL"
    ).upper()

# Select time period
time_period = st.sidebar.selectbox(
    "Select time period",
    ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"],
    index=5  # Default to 1 year
)

# Chart selection
chart_type = st.sidebar.multiselect(
    "Select charts to display",
    ["Price", "Candlestick", "Volume", "Moving Averages", "RSI", "Bollinger Bands"],
    default=["Price", "Volume", "Moving Averages"]
)

# Add "About this app" section
with st.sidebar.expander("About this app"):
    st.markdown("""
    **StockInsight** provides real-time financial analysis for stocks listed on major exchanges.
    
    **Data source**: Yahoo Finance via yfinance
    
    **Features**:
    - Real-time stock data
    - Historical price charts
    - Financial metrics
    - Technical indicators
    
    Built with Streamlit, Plotly, and Python.
    """)

# Load stock data with progress and error handling
with st.spinner(f"Loading data for {selected_ticker}..."):
    # First check if ticker is valid
    stock = get_stock_data(selected_ticker)
    
    if stock is None:
        st.error(f"Error: Could not find ticker '{selected_ticker}'. Please check the symbol and try again.")
        st.stop()
    
    # Get historical data
    historical_data = get_historical_data(selected_ticker, time_period)
    
    if historical_data is None or historical_data.empty:
        st.error(f"Error: Could not retrieve historical data for '{selected_ticker}'.")
        st.stop()
    
    # Get company info and metrics
    company_info = get_company_info(selected_ticker)
    key_metrics = get_key_metrics(selected_ticker)

# Display basic company info if available
if company_info:
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        try:
            company_name = company_info.get('shortName', selected_ticker)
            current_price = company_info.get('currentPrice', 'N/A')
            previous_close = company_info.get('previousClose', 'N/A')
            
            if current_price != 'N/A' and previous_close != 'N/A':
                price_change = current_price - previous_close
                price_change_pct = (price_change / previous_close) * 100
                
                price_color = "green" if price_change >= 0 else "red"
                price_arrow = "↑" if price_change >= 0 else "↓"
                
                st.metric(
                    label=company_name,
                    value=f"${current_price:.2f}",
                    delta=f"{price_arrow} ${abs(price_change):.2f} ({abs(price_change_pct):.2f}%)",
                    delta_color="normal" if price_change >= 0 else "inverse"
                )
            else:
                st.metric(label=company_name, value="N/A")
        except Exception as e:
            st.metric(label=selected_ticker, value="N/A")
    
    with col2:
        try:
            sector = company_info.get('sector', 'N/A')
            industry = company_info.get('industry', 'N/A')
            employees = company_info.get('fullTimeEmployees', 'N/A')
            
            st.markdown(f"**Sector**: {sector}")
            st.markdown(f"**Industry**: {industry}")
            st.markdown(f"**Employees**: {format_large_number(employees)}")
        except Exception:
            st.markdown("**Company Information**: Not available")
    
    with col3:
        try:
            market_cap = company_info.get('marketCap', 'N/A')
            st.metric(
                label="Market Cap",
                value=format_large_number(market_cap)
            )
        except Exception:
            st.metric(label="Market Cap", value="N/A")

# Display key financial metrics in a table
if key_metrics:
    st.subheader("Key Financial Metrics")
    
    # Format metrics for display
    display_metrics = {}
    for key, value in key_metrics.items():
        if isinstance(value, (int, float)):
            if key in ['Market Cap', 'Revenue', 'Avg Volume']:
                display_metrics[key] = format_large_number(value)
            elif key == 'Dividend Yield (%)':
                display_metrics[key] = f"{value:.2f}%" if value else "0.00%"
            else:
                display_metrics[key] = f"{value:.2f}" if value else "N/A"
        else:
            display_metrics[key] = "N/A"
    
    # Create a more visually appealing metrics display with columns
    cols = st.columns(4)
    metrics_list = list(display_metrics.items())
    
    for i, (metric, value) in enumerate(metrics_list):
        with cols[i % 4]:
            st.metric(label=metric, value=value)

# Display selected charts
if "Price" in chart_type:
    st.subheader("Price Chart")
    price_chart = create_price_chart(historical_data, selected_ticker)
    st.plotly_chart(price_chart, use_container_width=True)

if "Candlestick" in chart_type:
    st.subheader("Candlestick Chart")
    candlestick_chart = create_candlestick_chart(historical_data, selected_ticker)
    st.plotly_chart(candlestick_chart, use_container_width=True)

if "Volume" in chart_type:
    st.subheader("Trading Volume")
    volume_chart = create_volume_chart(historical_data, selected_ticker)
    st.plotly_chart(volume_chart, use_container_width=True)

if "Moving Averages" in chart_type:
    st.subheader("Moving Averages")
    ma_chart = create_moving_averages_chart(historical_data, selected_ticker)
    st.plotly_chart(ma_chart, use_container_width=True)

if "RSI" in chart_type:
    st.subheader("Relative Strength Index (RSI)")
    rsi_chart = create_rsi_chart(historical_data, selected_ticker)
    st.plotly_chart(rsi_chart, use_container_width=True)

if "Bollinger Bands" in chart_type:
    st.subheader("Bollinger Bands")
    bb_chart = create_bollinger_bands_chart(historical_data, selected_ticker)
    st.plotly_chart(bb_chart, use_container_width=True)

# Market overview section
st.subheader("Market Overview")

# Get data for popular stocks
with st.spinner("Loading market overview..."):
    popular_tickers = get_popular_tickers()[:5]  # Limit to 5 for performance
    market_data = {}
    
    for ticker in popular_tickers:
        try:
            info = get_company_info(ticker)
            if info:
                current_price = info.get('currentPrice', 'N/A')
                previous_close = info.get('previousClose', 'N/A')
                
                if current_price != 'N/A' and previous_close != 'N/A':
                    price_change = current_price - previous_close
                    price_change_pct = (price_change / previous_close) * 100
                    
                    market_data[ticker] = {
                        'Name': info.get('shortName', ticker),
                        'Price': current_price,
                        'Change': price_change,
                        'Change (%)': price_change_pct
                    }
        except Exception:
            continue

# Display market overview in columns
if market_data:
    cols = st.columns(len(market_data))
    
    for i, (ticker, data) in enumerate(market_data.items()):
        with cols[i]:
            price_color = "green" if data['Change'] >= 0 else "red"
            price_arrow = "↑" if data['Change'] >= 0 else "↓"
            
            st.metric(
                label=data['Name'],
                value=f"${data['Price']:.2f}",
                delta=f"{price_arrow} {abs(data['Change']):.2f} ({abs(data['Change (%)']):.2f}%)",
                delta_color="normal" if data['Change'] >= 0 else "inverse"
            )
else:
    st.info("Market overview data unavailable.")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: gray; font-size: 0.8em;">
        Data provided by Yahoo Finance via yfinance. Updated in real-time.
    </div>
""", unsafe_allow_html=True)
