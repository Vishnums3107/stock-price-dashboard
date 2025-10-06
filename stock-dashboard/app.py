import streamlit as st
from modules.data_fetcher import fetch_stock_data, get_stock_info, validate_date_range
from modules.indicators import sma, ema, rsi, macd, bollinger_bands, stochastic_oscillator, williams_r, atr, calculate_all_indicators
from modules.plotter import plot_stock_dashboard, plot_comparison_chart, create_summary_metrics_table
from modules.utils import export_data_to_csv, format_number, calculate_portfolio_metrics, get_popular_tickers, validate_tickers, create_indicator_config
from datetime import date, datetime, timedelta
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="📈 Stock Analysis Dashboard", 
    page_icon="📈", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
</style>
""", unsafe_allow_html=True)

# Main title
st.markdown('<h1 class="main-header">📈 Stock Price Analysis Dashboard</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.title("🔧 Configuration")

# Analysis mode selection
analysis_mode = st.sidebar.radio(
    "Analysis Mode",
    ["Single Stock", "Portfolio Comparison", "Popular Picks"],
    index=0 if "analysis_mode" not in st.session_state else ["Single Stock", "Portfolio Comparison", "Popular Picks"].index(st.session_state.analysis_mode)
)

# Update session state with current selection
st.session_state.analysis_mode = analysis_mode

if analysis_mode == "Single Stock":
    # Single stock analysis
    st.sidebar.subheader("Stock Selection")
    
    # Use session state ticker if available, otherwise default to AAPL
    default_ticker = st.session_state.get("ticker", "AAPL")
    ticker = st.sidebar.text_input("Enter Stock Ticker:", default_ticker).upper()
    
    # Update session state with current ticker
    st.session_state.ticker = ticker
    
    # Date range selection
    st.sidebar.subheader("Date Range")
    
    # Quick date range buttons
    date_option = st.sidebar.selectbox(
        "Quick Select:",
        ["Custom", "1 Month", "3 Months", "6 Months", "1 Year", "2 Years", "5 Years"]
    )
    
    if date_option == "Custom":
        start = st.sidebar.date_input("Start Date", date(2023, 1, 1))
        end = st.sidebar.date_input("End Date", date.today())
    else:
        end = date.today()
        if date_option == "1 Month":
            start = end - timedelta(days=30)
        elif date_option == "3 Months":
            start = end - timedelta(days=90)
        elif date_option == "6 Months":
            start = end - timedelta(days=180)
        elif date_option == "1 Year":
            start = end - timedelta(days=365)
        elif date_option == "2 Years":
            start = end - timedelta(days=730)
        elif date_option == "5 Years":
            start = end - timedelta(days=1825)
    
    # Technical Indicators
    st.sidebar.subheader("📊 Technical Indicators")
    
    indicators = []
    # Moving Averages
    with st.sidebar.expander("Moving Averages", expanded=True):
        if st.checkbox("20-day SMA"): indicators.append("SMA20")
        if st.checkbox("50-day SMA"): indicators.append("SMA50")
        if st.checkbox("200-day SMA"): indicators.append("SMA200")
        if st.checkbox("20-day EMA"): indicators.append("EMA20")
        if st.checkbox("Bollinger Bands"): indicators.append("Bollinger")
    
    # Momentum Indicators
    with st.sidebar.expander("Momentum Indicators"):
        if st.checkbox("RSI (14)"): indicators.append("RSI")
        if st.checkbox("MACD"): indicators.append("MACD")
        if st.checkbox("Stochastic"): indicators.append("Stochastic")
        if st.checkbox("Williams %R"): indicators.append("Williams_R")
        if st.checkbox("ATR"): indicators.append("ATR")
    
    # Analysis button
    if st.sidebar.button("🚀 Analyze Stock", type="primary"):
        if validate_date_range(start, end):
            # Fetch stock data
            data = fetch_stock_data(ticker, start, end)
            
            if not data.empty:
                # Get stock info
                stock_info = get_stock_info(ticker)
                
                # Create tabs for different views
                tab1, tab2, tab3, tab4 = st.tabs(["📈 Chart Analysis", "📊 Summary", "💾 Data Export", "ℹ️ Stock Info"])
                
                with tab1:
                    # Calculate indicators
                    if "SMA20" in indicators: data = sma(data, 20)
                    if "SMA50" in indicators: data = sma(data, 50)
                    if "SMA200" in indicators: data = sma(data, 200)
                    if "EMA20" in indicators: data = ema(data, 20)
                    if "RSI" in indicators: data = rsi(data)
                    if "MACD" in indicators: data = macd(data)
                    if "Bollinger" in indicators: data = bollinger_bands(data)
                    if "Stochastic" in indicators: data = stochastic_oscillator(data)
                    if "Williams_R" in indicators: data = williams_r(data)
                    if "ATR" in indicators: data = atr(data)
                    
                    # Plot dashboard
                    fig = plot_stock_dashboard(data, ticker, indicators)
                    st.plotly_chart(fig, use_container_width=True)
                
                with tab2:
                    # Summary metrics
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.subheader("📈 Key Metrics")
                        metrics_df = create_summary_metrics_table(data, ticker)
                        if not metrics_df.empty:
                            st.dataframe(metrics_df, hide_index=True)
                    
                    with col2:
                        st.subheader("🎯 Technical Signals")
                        if not data.empty:
                            current_price = data['Close'].iloc[-1]
                            
                            # RSI Signal
                            if 'RSI' in data.columns:
                                current_rsi = data['RSI'].iloc[-1]
                                if current_rsi > 70:
                                    st.error(f"🔴 RSI: {current_rsi:.1f} - Overbought")
                                elif current_rsi < 30:
                                    st.success(f"🟢 RSI: {current_rsi:.1f} - Oversold")
                                else:
                                    st.info(f"🔵 RSI: {current_rsi:.1f} - Neutral")
                            
                            # MACD Signal
                            if 'MACD' in data.columns and 'Signal' in data.columns:
                                macd_current = data['MACD'].iloc[-1]
                                signal_current = data['Signal'].iloc[-1]
                                if macd_current > signal_current:
                                    st.success("🟢 MACD: Bullish")
                                else:
                                    st.error("🔴 MACD: Bearish")
                            
                            # Moving Average Signal
                            if 'SMA50' in data.columns:
                                sma50_current = data['SMA50'].iloc[-1]
                                if current_price > sma50_current:
                                    st.success("🟢 Price above 50-day SMA")
                                else:
                                    st.error("🔴 Price below 50-day SMA")
                
                with tab3:
                    st.subheader("💾 Export Data")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("📥 Download Raw Data"):
                            csv_link = export_data_to_csv(data, f"{ticker}_raw_data")
                            if csv_link:
                                st.markdown(csv_link, unsafe_allow_html=True)
                    
                    with col2:
                        if st.button("📊 Download with Indicators"):
                            csv_link = export_data_to_csv(data, f"{ticker}_with_indicators")
                            if csv_link:
                                st.markdown(csv_link, unsafe_allow_html=True)
                    
                    # Display data preview
                    st.subheader("📋 Data Preview")
                    st.dataframe(data.tail(10))
                
                with tab4:
                    st.subheader("ℹ️ Company Information")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Company Name:** {stock_info['name']}")
                        st.write(f"**Sector:** {stock_info['sector']}")
                        st.write(f"**Industry:** {stock_info['industry']}")
                    
                    with col2:
                        st.write(f"**Market Cap:** {format_number(stock_info['market_cap'], 'market_cap')}")
                        st.write(f"**P/E Ratio:** {stock_info['pe_ratio']}")

elif analysis_mode == "Portfolio Comparison":
    # Portfolio comparison mode
    st.sidebar.subheader("Portfolio Setup")
    
    # Multiple ticker input
    tickers_input = st.sidebar.text_area(
        "Enter tickers (one per line):",
        value="AAPL\nMSFT\nGOOGL\nAMZN",
        height=100
    )
    
    tickers = [ticker.strip().upper() for ticker in tickers_input.split('\n') if ticker.strip()]
    tickers = validate_tickers(tickers)
    
    if len(tickers) > 10:
        st.sidebar.warning("⚠️ Maximum 10 stocks allowed for comparison")
        tickers = tickers[:10]
    
    # Date range
    end_date = date.today()
    start_date = st.sidebar.date_input("Start Date", date(2023, 1, 1))
    
    if st.sidebar.button("🔍 Compare Stocks", type="primary"):
        if len(tickers) >= 2:
            data_dict = {}
            progress_bar = st.progress(0)
            
            for i, ticker in enumerate(tickers):
                data = fetch_stock_data(ticker, start_date, end_date)
                if not data.empty:
                    data_dict[ticker] = data
                progress_bar.progress((i + 1) / len(tickers))
            
            progress_bar.empty()
            
            if len(data_dict) >= 2:
                # Create comparison chart
                comparison_fig = plot_comparison_chart(data_dict, list(data_dict.keys()))
                st.plotly_chart(comparison_fig, use_container_width=True)
                
                # Portfolio metrics
                st.subheader("📊 Portfolio Analysis")
                portfolio_metrics = calculate_portfolio_metrics(data_dict)
                
                if portfolio_metrics:
                    cols = st.columns(len(portfolio_metrics))
                    for i, (metric, value) in enumerate(portfolio_metrics.items()):
                        cols[i].metric(metric, value)
                
                # Individual stock performance table
                st.subheader("📈 Individual Performance")
                performance_data = []
                
                for ticker, data in data_dict.items():
                    if not data.empty:
                        start_price = data['Close'].iloc[0].item()
                        end_price = data['Close'].iloc[-1].item()
                        total_return = ((end_price - start_price) / start_price) * 100
                        
                        performance_data.append({
                            'Ticker': ticker,
                            'Start Price': f"${start_price:.2f}",
                            'Current Price': f"${end_price:.2f}",
                            'Total Return': f"{total_return:.2f}%"
                        })
                
                if performance_data:
                    st.dataframe(pd.DataFrame(performance_data), hide_index=True)
            else:
                st.error("⚠️ Could not fetch data for enough stocks to compare")
        else:
            st.error("⚠️ Please enter at least 2 ticker symbols")

elif analysis_mode == "Popular Picks":
    # Popular stocks mode
    st.sidebar.subheader("Popular Categories")
    
    popular_tickers = get_popular_tickers()
    selected_category = st.sidebar.selectbox("Choose Category:", list(popular_tickers.keys()))
    
    category_tickers = popular_tickers[selected_category]
    
    # Display popular tickers
    st.subheader(f"📈 {selected_category} Stocks")
    
    cols = st.columns(3)
    for i, ticker in enumerate(category_tickers):
        with cols[i % 3]:
            if st.button(f"📊 Analyze {ticker}", key=f"popular_{ticker}"):
                # Switch to single stock analysis mode and set ticker
                st.session_state.analysis_mode = "Single Stock"
                st.session_state.ticker = ticker
                st.rerun()
    
    # Quick comparison for category
    if st.sidebar.button(f"🔍 Compare All {selected_category}"):
        end_date = date.today()
        start_date = end_date - timedelta(days=365)  # 1 year comparison
        
        data_dict = {}
        progress_bar = st.progress(0)
        
        for i, ticker in enumerate(category_tickers):
            data = fetch_stock_data(ticker, start_date, end_date)
            if not data.empty:
                data_dict[ticker] = data
            progress_bar.progress((i + 1) / len(category_tickers))
        
        progress_bar.empty()
        
        if data_dict:
            comparison_fig = plot_comparison_chart(data_dict, list(data_dict.keys()))
            st.plotly_chart(comparison_fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        📈 Stock Analysis Dashboard | Built with Streamlit, yfinance, and Plotly<br>
        ⚠️ For educational purposes only. Not financial advice.
    </div>
    """, 
    unsafe_allow_html=True
)
