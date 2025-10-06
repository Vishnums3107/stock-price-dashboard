import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import streamlit as st

def plot_stock_dashboard(data, ticker, indicators=[]):
    """
    Create an interactive stock dashboard with multiple subplots.
    
    Args:
        data (pd.DataFrame): Stock data with indicators
        ticker (str): Stock ticker symbol
        indicators (list): List of indicators to display
    
    Returns:
        plotly.graph_objects.Figure: Interactive dashboard figure
    """
    # Determine number of rows based on indicators
    num_rows = 2  # Price and Volume are always included
    if 'RSI' in data.columns or any('RSI' in ind for ind in indicators):
        num_rows += 1
    if 'MACD' in data.columns or any('MACD' in ind for ind in indicators):
        num_rows += 1
    if any('Stochastic' in str(data.columns) for _ in [1]) or '%K' in data.columns:
        num_rows += 1
    
    # Create subplot titles
    subplot_titles = ["Price & Indicators", "Volume"]
    row_heights = [0.5, 0.15]
    
    if 'RSI' in data.columns or any('RSI' in ind for ind in indicators):
        subplot_titles.append("RSI")
        row_heights.append(0.15)
    if 'MACD' in data.columns or any('MACD' in ind for ind in indicators):
        subplot_titles.append("MACD")
        row_heights.append(0.2)
    if '%K' in data.columns:
        subplot_titles.append("Stochastic")
        row_heights.append(0.15)
    
    # Normalize row heights
    row_heights = [h/sum(row_heights) for h in row_heights]
    
    fig = make_subplots(
        rows=num_rows, cols=1, 
        shared_xaxes=True,
        row_heights=row_heights,
        vertical_spacing=0.02,
        subplot_titles=subplot_titles
    )

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name=f"{ticker} Price",
            showlegend=False
        ), 
        row=1, col=1
    )
    
    # Moving Averages
    ma_colors = ['#FFA500', '#32CD32', '#FF69B4', '#00CED1', '#FFD700']
    color_idx = 0
    
    for ind in indicators:
        if ind in data.columns and ('SMA' in ind or 'EMA' in ind):
            fig.add_trace(
                go.Scatter(
                    x=data.index, 
                    y=data[ind], 
                    name=ind,
                    line=dict(color=ma_colors[color_idx % len(ma_colors)], width=2)
                ), 
                row=1, col=1
            )
            color_idx += 1
    
    # Bollinger Bands
    if 'BB_Upper' in data.columns and 'BB_Lower' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['BB_Upper'], 
                name='BB Upper',
                line=dict(color='rgba(173,216,230,0.5)', width=1)
            ), 
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['BB_Lower'], 
                name='BB Lower',
                line=dict(color='rgba(173,216,230,0.5)', width=1),
                fill='tonexty',
                fillcolor='rgba(173,216,230,0.1)'
            ), 
            row=1, col=1
        )

    # Volume
    colors = ['red' if close < open else 'green' 
              for close, open in zip(data['Close'], data['Open'])]
    
    fig.add_trace(
        go.Bar(
            x=data.index, 
            y=data['Volume'], 
            name="Volume",
            marker_color=colors,
            showlegend=False
        ), 
        row=2, col=1
    )

    current_row = 3

    # RSI
    if 'RSI' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['RSI'], 
                name="RSI",
                line=dict(color='orange', width=2)
            ), 
            row=current_row, col=1
        )
        fig.add_hline(y=70, line_dash="dash", row=current_row, col=1, 
                      line_color="red", annotation_text="Overbought (70)")
        fig.add_hline(y=30, line_dash="dash", row=current_row, col=1, 
                      line_color="green", annotation_text="Oversold (30)")
        current_row += 1

    # MACD
    if 'MACD' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['MACD'], 
                name="MACD",
                line=dict(color='blue', width=2)
            ), 
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['Signal'], 
                name="Signal",
                line=dict(color='red', width=2)
            ), 
            row=current_row, col=1
        )
        # MACD Histogram
        colors = ['green' if val >= 0 else 'red' for val in data['Histogram']]
        fig.add_trace(
            go.Bar(
                x=data.index, 
                y=data['Histogram'], 
                name="MACD Histogram",
                marker_color=colors,
                opacity=0.7
            ), 
            row=current_row, col=1
        )
        current_row += 1
    
    # Stochastic Oscillator
    if '%K' in data.columns and '%D' in data.columns:
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['%K'], 
                name="%K",
                line=dict(color='blue', width=2)
            ), 
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data.index, 
                y=data['%D'], 
                name="%D",
                line=dict(color='red', width=2)
            ), 
            row=current_row, col=1
        )
        fig.add_hline(y=80, line_dash="dash", row=current_row, col=1, 
                      line_color="red", annotation_text="Overbought (80)")
        fig.add_hline(y=20, line_dash="dash", row=current_row, col=1, 
                      line_color="green", annotation_text="Oversold (20)")

    # Update layout
    fig.update_layout(
        title=f"{ticker} - Stock Analysis Dashboard",
        template="plotly_dark",
        hovermode="x unified",
        showlegend=True,
        height=800,
        xaxis_rangeslider_visible=False
    )
    
    # Update all x-axes
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    
    return fig

def plot_comparison_chart(data_dict, tickers):
    """
    Create a comparison chart for multiple stocks.
    
    Args:
        data_dict (dict): Dictionary with ticker as key and data as value
        tickers (list): List of ticker symbols
    
    Returns:
        plotly.graph_objects.Figure: Comparison chart
    """
    fig = go.Figure()
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    
    for i, ticker in enumerate(tickers):
        if ticker in data_dict and not data_dict[ticker].empty:
            # Normalize prices to percentage change from first day
            normalized_prices = ((data_dict[ticker]['Close'] / data_dict[ticker]['Close'].iloc[0]) - 1) * 100
            
            fig.add_trace(
                go.Scatter(
                    x=data_dict[ticker].index,
                    y=normalized_prices,
                    name=f"{ticker}",
                    line=dict(color=colors[i % len(colors)], width=2)
                )
            )
    
    fig.update_layout(
        title="Stock Price Comparison (Normalized %)",
        template="plotly_dark",
        hovermode="x unified",
        showlegend=True,
        height=600,
        yaxis_title="Percentage Change (%)",
        xaxis_title="Date"
    )
    
    return fig

def create_summary_metrics_table(data, ticker):
    """
    Create a summary table with key metrics.
    
    Args:
        data (pd.DataFrame): Stock data
        ticker (str): Stock ticker symbol
    
    Returns:
        pd.DataFrame: Summary metrics
    """
    if data.empty:
        return pd.DataFrame()
    
    current_price = float(data['Close'].iloc[-1])
    open_price = float(data['Open'].iloc[-1])
    high_52w = float(data['High'].rolling(252).max().iloc[-1])
    low_52w = float(data['Low'].rolling(252).min().iloc[-1])
    avg_volume = float(data['Volume'].rolling(30).mean().iloc[-1])
    
    metrics = {
        'Metric': [
            'Current Price', 'Daily Change', 'Daily Change %', 
            '52W High', '52W Low', '30D Avg Volume'
        ],
        'Value': [
            f"${current_price:.2f}",
            f"${current_price - open_price:.2f}",
            f"{((current_price - open_price) / open_price) * 100:.2f}%",
            f"${high_52w:.2f}",
            f"${low_52w:.2f}",
            f"{avg_volume:,.0f}"
        ]
    }
    
    return pd.DataFrame(metrics)
