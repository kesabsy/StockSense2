import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Union, Optional

def get_stock_data(ticker: str, period: str = "1y") -> Optional[yf.Ticker]:
    """
    Fetch stock data for a specific ticker.
    
    Args:
        ticker: Stock symbol
        period: Time period for historical data
        
    Returns:
        yfinance Ticker object or None if ticker is invalid
    """
    try:
        stock = yf.Ticker(ticker)
        # Try to access info to validate the ticker
        _ = stock.info
        return stock
    except Exception:
        return None

def get_historical_data(ticker: str, period: str = "1y") -> Optional[pd.DataFrame]:
    """
    Get historical price data for a stock.
    
    Args:
        ticker: Stock symbol
        period: Time period for historical data (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        
    Returns:
        DataFrame with historical data or None if data fetch fails
    """
    try:
        data = yf.download(ticker, period=period, progress=False)
        if data.empty:
            return None
        return data
    except Exception:
        return None

def get_multiple_stocks_data(tickers: List[str], period: str = "1y") -> Dict[str, pd.DataFrame]:
    """
    Get historical data for multiple stocks.
    
    Args:
        tickers: List of stock symbols
        period: Time period for historical data
        
    Returns:
        Dictionary with ticker as key and DataFrame with historical data as value
    """
    data = {}
    for ticker in tickers:
        stock_data = get_historical_data(ticker, period)
        if stock_data is not None:
            data[ticker] = stock_data
    return data

def get_company_info(ticker: str) -> Optional[Dict]:
    """
    Get company information for a stock.
    
    Args:
        ticker: Stock symbol
        
    Returns:
        Dictionary with company information or None if data fetch fails
    """
    stock = get_stock_data(ticker)
    if stock is None:
        return None
    
    try:
        info = stock.info
        return info
    except Exception:
        return None

def get_key_metrics(ticker: str) -> Optional[Dict]:
    """
    Get key financial metrics for a stock.
    
    Args:
        ticker: Stock symbol
        
    Returns:
        Dictionary with key metrics or None if data fetch fails
    """
    info = get_company_info(ticker)
    if info is None:
        return None
    
    metrics = {}
    try:
        metrics = {
            'Market Cap': info.get('marketCap'),
            'PE Ratio': info.get('trailingPE'),
            'Forward PE': info.get('forwardPE'),
            'Dividend Yield (%)': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
            '52 Week High': info.get('fiftyTwoWeekHigh'),
            '52 Week Low': info.get('fiftyTwoWeekLow'),
            'Avg Volume': info.get('averageVolume'),
            'Beta': info.get('beta'),
            'EPS': info.get('trailingEps'),
            'Target Price': info.get('targetMeanPrice'),
            'Revenue': info.get('totalRevenue'),
        }
    except Exception:
        pass
    
    return metrics

def create_price_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create an interactive price chart for a stock.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=data['Close'], 
            mode='lines',
            name='Close Price',
            line=dict(color='#00C805', width=2),
        )
    )
    
    fig.update_layout(
        title=f'{ticker} Stock Price',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=0, r=0, t=40, b=0),
        height=500,
    )
    
    return fig

def create_volume_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create a volume chart for a stock.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    fig = go.Figure()
    
    fig.add_trace(
        go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker=dict(color='rgba(100, 149, 237, 0.8)'),
        )
    )
    
    fig.update_layout(
        title=f'{ticker} Trading Volume',
        xaxis_title='Date',
        yaxis_title='Volume',
        template='plotly_dark',
        hovermode='x unified',
        margin=dict(l=0, r=0, t=40, b=0),
        height=300,
    )
    
    return fig

def calculate_moving_averages(data: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate 50-day and 200-day moving averages for stock data.
    
    Args:
        data: DataFrame with historical price data
        
    Returns:
        Tuple of Series with 50-day and 200-day moving averages
    """
    ma50 = data['Close'].rolling(window=50).mean()
    ma200 = data['Close'].rolling(window=200).mean()
    return ma50, ma200

def create_moving_averages_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create a chart with price and moving averages.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    ma50, ma200 = calculate_moving_averages(data)
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=data['Close'], 
            mode='lines',
            name='Close Price',
            line=dict(color='#00C805', width=2),
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=ma50, 
            mode='lines',
            name='50-Day MA',
            line=dict(color='#FF9500', width=1.5),
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=ma200, 
            mode='lines',
            name='200-Day MA',
            line=dict(color='#FF3B30', width=1.5),
        )
    )
    
    fig.update_layout(
        title=f'{ticker} Price with Moving Averages',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=0, r=0, t=40, b=0),
        height=500,
    )
    
    return fig

def calculate_rsi(data: pd.DataFrame, window: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI) for a stock.
    
    Args:
        data: DataFrame with historical price data
        window: Period for RSI calculation
        
    Returns:
        Series with RSI values
    """
    delta = data['Close'].diff()
    gain = delta.where(delta > 0, 0).fillna(0)
    loss = -delta.where(delta < 0, 0).fillna(0)
    
    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def create_rsi_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create an RSI chart for a stock.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    rsi = calculate_rsi(data)
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=rsi, 
            mode='lines',
            name='RSI',
            line=dict(color='#5AC8FA', width=2),
        )
    )
    
    # Add overbought/oversold lines
    fig.add_hline(y=70, line_dash="dash", line_color="red")
    fig.add_hline(y=30, line_dash="dash", line_color="green")
    
    fig.update_layout(
        title=f'{ticker} Relative Strength Index (RSI)',
        xaxis_title='Date',
        yaxis_title='RSI',
        template='plotly_dark',
        hovermode='x unified',
        margin=dict(l=0, r=0, t=40, b=0),
        height=300,
    )
    
    return fig

def get_popular_tickers() -> List[str]:
    """
    Get a list of popular stock tickers.
    
    Returns:
        List of popular stock tickers
    """
    return [
        'AAPL',   # Apple
        'MSFT',   # Microsoft
        'GOOGL',  # Alphabet (Google)
        'AMZN',   # Amazon
        'META',   # Meta (Facebook)
        'TSLA',   # Tesla
        'NVDA',   # NVIDIA
        'JPM',    # JPMorgan Chase
        'V',      # Visa
        'WMT',    # Walmart
    ]

def format_large_number(num: Union[int, float, None]) -> str:
    """
    Format large numbers in a readable format (K, M, B, T).
    
    Args:
        num: Number to format
        
    Returns:
        Formatted string
    """
    if num is None:
        return "N/A"
    
    if isinstance(num, (int, float)):
        abs_num = abs(num)
        if abs_num >= 1_000_000_000_000:
            return f"{num / 1_000_000_000_000:.2f}T"
        elif abs_num >= 1_000_000_000:
            return f"{num / 1_000_000_000:.2f}B"
        elif abs_num >= 1_000_000:
            return f"{num / 1_000_000:.2f}M"
        elif abs_num >= 1_000:
            return f"{num / 1_000:.2f}K"
        else:
            return f"{num:.2f}"
    else:
        return "N/A"

def get_company_financials(ticker: str) -> Optional[Dict]:
    """
    Get financial data for a company.
    
    Args:
        ticker: Stock symbol
        
    Returns:
        Dictionary with financial data or None if data fetch fails
    """
    stock = get_stock_data(ticker)
    if stock is None:
        return None
    
    try:
        income_stmt = stock.income_stmt
        balance_sheet = stock.balance_sheet
        cash_flow = stock.cashflow
        
        return {
            'income_stmt': income_stmt,
            'balance_sheet': balance_sheet,
            'cash_flow': cash_flow
        }
    except Exception:
        return None

def create_candlestick_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create a candlestick chart for a stock.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    fig = go.Figure(
        data=[
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                increasing_line_color='green',
                decreasing_line_color='red'
            )
        ]
    )
    
    fig.update_layout(
        title=f'{ticker} Candlestick Chart',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        xaxis_rangeslider_visible=False,
        margin=dict(l=0, r=0, t=40, b=0),
        height=500,
    )
    
    return fig

def calculate_bollinger_bands(data: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Bollinger Bands for a stock.
    
    Args:
        data: DataFrame with historical price data
        window: Period for moving average calculation
        num_std: Number of standard deviations for bands
        
    Returns:
        Tuple of Series with middle band, upper band, and lower band
    """
    middle_band = data['Close'].rolling(window=window).mean()
    std_dev = data['Close'].rolling(window=window).std()
    
    upper_band = middle_band + (std_dev * num_std)
    lower_band = middle_band - (std_dev * num_std)
    
    return middle_band, upper_band, lower_band

def create_bollinger_bands_chart(data: pd.DataFrame, ticker: str) -> go.Figure:
    """
    Create a chart with price and Bollinger Bands.
    
    Args:
        data: DataFrame with historical price data
        ticker: Stock symbol
        
    Returns:
        Plotly figure object
    """
    middle_band, upper_band, lower_band = calculate_bollinger_bands(data)
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=data['Close'], 
            mode='lines',
            name='Close Price',
            line=dict(color='#00C805', width=2),
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=middle_band, 
            mode='lines',
            name='20-Day MA',
            line=dict(color='#FF9500', width=1.5),
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=upper_band, 
            mode='lines',
            name='Upper Band',
            line=dict(color='#FF3B30', width=1),
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=data.index, 
            y=lower_band, 
            mode='lines',
            name='Lower Band',
            line=dict(color='#FF3B30', width=1),
            fill='tonexty',
            fillcolor='rgba(255, 59, 48, 0.1)',
        )
    )
    
    fig.update_layout(
        title=f'{ticker} Price with Bollinger Bands',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=0, r=0, t=40, b=0),
        height=500,
    )
    
    return fig
