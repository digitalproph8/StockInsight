import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime, timedelta
import numpy as np
import io
import time
from utils.data_fetcher import StockDataFetcher
from utils.chart_utils import ChartGenerator
from utils.styling import apply_custom_css

# Page configuration
st.set_page_config(
    page_title="Professional Stock Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
apply_custom_css()

# Initialize session state
if 'stock_data' not in st.session_state:
    st.session_state.stock_data = None
if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = ""
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = []
if 'watchlist_data' not in st.session_state:
    st.session_state.watchlist_data = {}
if 'show_comparison' not in st.session_state:
    st.session_state.show_comparison = False

# Initialize utilities
data_fetcher = StockDataFetcher()
chart_generator = ChartGenerator()

def main():
    # Header
    st.title("📈 Professional Stock Analysis")
    st.markdown("*Real-time financial data analysis with interactive charts and comprehensive metrics*")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🔍 Stock Search")
        
        # Popular stock symbols for quick selection
        popular_stocks = {
            "Technology": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "NFLX"],
            "Finance": ["JPM", "BAC", "WFC", "GS", "MS", "C", "V", "MA"],
            "Healthcare": ["JNJ", "PFE", "UNH", "ABBV", "TMO", "MRK", "CVS", "MDT"],
            "Energy": ["XOM", "CVX", "COP", "EOG", "SLB", "MPC", "VLO", "PSX"],
            "Consumer": ["KO", "PEP", "WMT", "HD", "MCD", "NKE", "SBUX", "DIS"],
            "ETFs": ["SPY", "QQQ", "IWM", "VTI", "VOO", "ARKK", "XLF", "XLE"]
        }
        
        # Quick stock selection
        st.subheader("🚀 Popular Stocks")
        selected_category = st.selectbox("Category", list(popular_stocks.keys()))
        
        # Display popular stocks as buttons
        cols = st.columns(4)
        for i, stock in enumerate(popular_stocks[selected_category]):
            with cols[i % 4]:
                if st.button(stock, key=f"quick_{stock}"):
                    st.session_state.selected_symbol = stock
                    symbol = stock
                    st.rerun()
        
        st.markdown("---")
        
        # Manual stock symbol input
        symbol = st.text_input(
            "Or Enter Custom Symbol",
            value=st.session_state.selected_symbol,
            placeholder="e.g., AAPL, GOOGL, MSFT",
            help="Enter a valid stock symbol (ticker)"
        ).upper()
        
        # Time period selection
        period_options = {
            "1 Day": "1d",
            "5 Days": "5d",
            "1 Month": "1mo",
            "3 Months": "3mo",
            "6 Months": "6mo",
            "1 Year": "1y",
            "2 Years": "2y",
            "5 Years": "5y"
        }
        
        selected_period = st.selectbox(
            "Time Period",
            options=list(period_options.keys()),
            index=6  # Default to 1 Year
        )
        
        # Chart type selection
        chart_type = st.selectbox(
            "Chart Type",
            options=["Line Chart", "Candlestick Chart", "Volume Chart", "Technical Indicators"],
            index=0
        )
        
        # Advanced indicators selection
        if chart_type == "Technical Indicators":
            st.subheader("📊 Indicators")
            indicators = st.multiselect(
                "Select Indicators",
                options=["RSI", "MACD", "Bollinger Bands", "Stochastic", "Williams %R"],
                default=["RSI", "MACD"]
            )
        
        # Action buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Analyze Stock", type="primary", use_container_width=True):
                if symbol:
                    with st.spinner("Fetching stock data..."):
                        try:
                            stock_data = data_fetcher.fetch_stock_data(symbol, period_options[selected_period])
                            if stock_data is not None:
                                st.session_state.stock_data = stock_data
                                st.session_state.selected_symbol = symbol
                                st.success(f"✅ Data loaded for {symbol}")
                            else:
                                st.error("❌ Invalid stock symbol or no data available")
                        except Exception as e:
                            st.error(f"❌ Error fetching data: {str(e)}")
                else:
                    st.warning("⚠️ Please enter a stock symbol")
        
        with col2:
            if st.button("➕ Add to Watchlist", use_container_width=True):
                if symbol and symbol not in st.session_state.watchlist:
                    with st.spinner(f"Adding {symbol} to watchlist..."):
                        try:
                            stock_data = data_fetcher.fetch_stock_data(symbol, period_options[selected_period])
                            if stock_data is not None:
                                st.session_state.watchlist.append(symbol)
                                st.session_state.watchlist_data[symbol] = stock_data
                                st.success(f"✅ {symbol} added to watchlist")
                            else:
                                st.error("❌ Invalid stock symbol")
                        except Exception as e:
                            st.error(f"❌ Error adding stock: {str(e)}")
                elif symbol in st.session_state.watchlist:
                    st.warning(f"⚠️ {symbol} is already in watchlist")
                else:
                    st.warning("⚠️ Please enter a stock symbol")
        
        # Watchlist management
        if st.session_state.watchlist:
            st.markdown("---")
            st.subheader("📋 My Watchlist")
            
            # Display watchlist stocks with live status
            for i, watch_symbol in enumerate(st.session_state.watchlist):
                # Get live status
                live_status = data_fetcher.get_live_status(watch_symbol)
                
                col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
                
                with col1:
                    if live_status:
                        price_color = "🟢" if live_status['price_change'] >= 0 else "🔴"
                        st.markdown(f"**{watch_symbol}** - ${live_status['current_price']:.2f} {price_color}")
                        st.caption(f"{live_status['trend']} • {live_status['market_status']}")
                    elif watch_symbol in st.session_state.watchlist_data:
                        current_price = st.session_state.watchlist_data[watch_symbol]['Close'].iloc[-1]
                        st.write(f"**{watch_symbol}** - ${current_price:.2f}")
                    else:
                        st.write(f"**{watch_symbol}**")
                
                with col2:
                    if live_status:
                        change_color = "green" if live_status['price_change'] >= 0 else "red"
                        st.markdown(f"<span style='color: {change_color}'>{'+'if live_status['price_change'] >= 0 else ''}{live_status['price_change']:.2f} ({live_status['price_change_pct']:.2f}%)</span>", unsafe_allow_html=True)
                        st.caption(f"Updated: {live_status['last_updated']}")
                
                with col3:
                    if st.button("📊", key=f"analyze_{i}", help=f"Analyze {watch_symbol}"):
                        st.session_state.stock_data = st.session_state.watchlist_data[watch_symbol]
                        st.session_state.selected_symbol = watch_symbol
                        st.rerun()
                
                with col4:
                    if st.button("🗑️", key=f"remove_{i}", help=f"Remove {watch_symbol}"):
                        st.session_state.watchlist.remove(watch_symbol)
                        if watch_symbol in st.session_state.watchlist_data:
                            del st.session_state.watchlist_data[watch_symbol]
                        st.rerun()
            
            # Action buttons for watchlist
            col1, col2 = st.columns(2)
            
            with col1:
                if len(st.session_state.watchlist) >= 2:
                    if st.button("📈 Compare All Stocks", type="secondary", use_container_width=True):
                        st.session_state.show_comparison = True
            
            with col2:
                if st.button("🔄 Refresh Live Data", use_container_width=True):
                    st.rerun()
            
            # Auto-refresh option
            auto_refresh = st.checkbox("🔄 Auto-refresh every 30 seconds", value=False)
            if auto_refresh:
                time.sleep(30)
                st.rerun()
    
    # Stock comparison section
    if st.session_state.get('show_comparison', False) and len(st.session_state.watchlist) >= 2:
        st.header("📊 Stock Comparison")
        
        # Create comparison chart
        comparison_fig = chart_generator.create_comparison_chart(
            st.session_state.watchlist_data, 
            list(st.session_state.watchlist)
        )
        st.plotly_chart(comparison_fig, use_container_width=True)
        
        # Comparison metrics table
        st.subheader("📈 Comparison Metrics")
        comparison_data = []
        
        for symbol in st.session_state.watchlist:
            if symbol in st.session_state.watchlist_data:
                data = st.session_state.watchlist_data[symbol]
                current_price = data['Close'].iloc[-1]
                if len(data) >= 2:
                    prev_price = data['Close'].iloc[-2]
                    change_pct = ((current_price - prev_price) / prev_price * 100)
                else:
                    change_pct = 0
                
                high_52w = data['High'].max()
                low_52w = data['Low'].min()
                volume = data['Volume'].iloc[-1]
                
                comparison_data.append({
                    'Symbol': symbol,
                    'Current Price': f"${current_price:.2f}",
                    'Change %': f"{change_pct:.2f}%",
                    '52W High': f"${high_52w:.2f}",
                    '52W Low': f"${low_52w:.2f}",
                    'Volume': f"{volume:,.0f}"
                })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
        if st.button("❌ Close Comparison", use_container_width=True):
            st.session_state.show_comparison = False
            st.rerun()
        
        st.markdown("---")
    
    # Main content area
    if st.session_state.stock_data is not None:
        stock_data = st.session_state.stock_data
        symbol = st.session_state.selected_symbol
        
        # Stock info header
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            current_price = stock_data['Close'].iloc[-1]
            # Calculate price change if we have at least 2 data points
            if len(stock_data) >= 2:
                prev_price = stock_data['Close'].iloc[-2]
                price_change_pct = ((current_price - prev_price) / prev_price * 100)
                delta_value = f"{price_change_pct:.2f}%"
            else:
                delta_value = None
            
            st.metric(
                label="Current Price",
                value=f"${current_price:.2f}",
                delta=delta_value
            )
        
        with col2:
            volume = stock_data['Volume'].iloc[-1]
            st.metric(
                label="Volume",
                value=f"{volume:,.0f}"
            )
        
        with col3:
            high_52w = stock_data['High'].max()
            st.metric(
                label="52W High",
                value=f"${high_52w:.2f}"
            )
        
        with col4:
            low_52w = stock_data['Low'].min()
            st.metric(
                label="52W Low",
                value=f"${low_52w:.2f}"
            )
        
        # Charts section
        st.header("📊 Interactive Charts")
        
        # Generate and display chart
        if chart_type == "Line Chart":
            fig = chart_generator.create_line_chart(stock_data, symbol)
        elif chart_type == "Candlestick Chart":
            fig = chart_generator.create_candlestick_chart(stock_data, symbol)
        elif chart_type == "Volume Chart":
            fig = chart_generator.create_volume_chart(stock_data, symbol)
        else:  # Technical Indicators
            # Default indicators if none selected
            selected_indicators = indicators if 'indicators' in locals() and indicators else ["RSI", "MACD"]
            fig = chart_generator.create_advanced_indicators_chart(stock_data, symbol, selected_indicators)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Stock Vision/Insights section
        st.header("🔮 Stock Vision & Insights")
        
        with st.spinner("Generating insights..."):
            insights = data_fetcher.generate_stock_insights(symbol, stock_data)
        
        # Company information
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Company Overview")
            st.write(f"**Company:** {insights.get('company_name', symbol)}")
            st.write(f"**Sector:** {insights.get('sector', 'N/A')}")
            st.write(f"**Industry:** {insights.get('industry', 'N/A')}")
            
            if insights.get('market_cap'):
                market_cap_b = insights['market_cap'] / 1e9
                st.write(f"**Market Cap:** ${market_cap_b:.2f}B")
            
            if insights.get('pe_ratio'):
                st.write(f"**P/E Ratio:** {insights['pe_ratio']:.2f}")
        
        with col2:
            # Live status for current stock
            live_status = data_fetcher.get_live_status(symbol)
            if live_status:
                st.subheader("📡 Live Status")
                price_color = "🟢" if live_status['price_change'] >= 0 else "🔴"
                st.markdown(f"**Current Price:** ${live_status['current_price']:.2f} {price_color}")
                
                change_color = "green" if live_status['price_change'] >= 0 else "red"
                st.markdown(f"**Change:** <span style='color: {change_color}'>{'+'if live_status['price_change'] >= 0 else ''}{live_status['price_change']:.2f} ({live_status['price_change_pct']:.2f}%)</span>", unsafe_allow_html=True)
                
                st.write(f"**Trend:** {live_status['trend']}")
                st.write(f"**Market:** {live_status['market_status']}")
                st.caption(f"Last updated: {live_status['last_updated']}")
        
        # AI-powered insights
        if insights.get('insights'):
            st.subheader("🧠 AI Analysis")
            
            for insight in insights['insights']:
                st.info(insight)
        
        # Enhanced Technical Analysis
        st.header("📈 Advanced Technical Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("📊 Moving Averages")
            if len(stock_data) >= 200:
                ma_10 = stock_data['Close'].rolling(window=10).mean().iloc[-1]
                ma_20 = stock_data['Close'].rolling(window=20).mean().iloc[-1]
                ma_50 = stock_data['Close'].rolling(window=50).mean().iloc[-1]
                ma_200 = stock_data['Close'].rolling(window=200).mean().iloc[-1]
                current_price = stock_data['Close'].iloc[-1]
                
                st.metric("10-Day MA", f"${ma_10:.2f}", f"{((current_price - ma_10) / ma_10 * 100):.2f}%")
                st.metric("20-Day MA", f"${ma_20:.2f}", f"{((current_price - ma_20) / ma_20 * 100):.2f}%")
                st.metric("50-Day MA", f"${ma_50:.2f}", f"{((current_price - ma_50) / ma_50 * 100):.2f}%")
                st.metric("200-Day MA", f"${ma_200:.2f}", f"{((current_price - ma_200) / ma_200 * 100):.2f}%")
            else:
                st.info("Insufficient data for all moving averages")
        
        with col2:
            st.subheader("🎯 Oscillators")
            
            # RSI
            delta = stock_data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]
            
            rsi_signal = "🔴 Overbought" if current_rsi > 70 else "🟢 Oversold" if current_rsi < 30 else "🟡 Neutral"
            st.metric("RSI (14)", f"{current_rsi:.2f}", rsi_signal)
            
            # Stochastic
            if len(stock_data) >= 14:
                k_period = 14
                low_min = stock_data['Low'].rolling(window=k_period).min().iloc[-1]
                high_max = stock_data['High'].rolling(window=k_period).max().iloc[-1]
                current_close = stock_data['Close'].iloc[-1]
                stoch_k = 100 * ((current_close - low_min) / (high_max - low_min))
                
                stoch_signal = "🔴 Overbought" if stoch_k > 80 else "🟢 Oversold" if stoch_k < 20 else "🟡 Neutral"
                st.metric("Stochastic %K", f"{stoch_k:.2f}", stoch_signal)
            
            # Williams %R
            if len(stock_data) >= 14:
                period = 14
                high_max = stock_data['High'].rolling(window=period).max().iloc[-1]
                low_min = stock_data['Low'].rolling(window=period).min().iloc[-1]
                williams_r = -100 * ((high_max - current_close) / (high_max - low_min))
                
                wr_signal = "🔴 Overbought" if williams_r > -20 else "🟢 Oversold" if williams_r < -80 else "🟡 Neutral"
                st.metric("Williams %R", f"{williams_r:.2f}", wr_signal)
        
        with col3:
            st.subheader("⚡ Risk & Momentum")
            
            # Volatility
            returns = stock_data['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252) * 100
            vol_signal = "⚡ High" if volatility > 30 else "🧘 Low" if volatility < 15 else "📊 Normal"
            st.metric("Annual Volatility", f"{volatility:.2f}%", vol_signal)
            
            # Momentum (Rate of Change)
            if len(stock_data) >= 10:
                roc_period = 10
                roc = ((stock_data['Close'].iloc[-1] - stock_data['Close'].iloc[-roc_period]) / 
                       stock_data['Close'].iloc[-roc_period] * 100)
                roc_signal = "🚀 Strong+" if roc > 5 else "❄️ Weak-" if roc < -5 else "➡️ Neutral"
                st.metric("10-Day Momentum", f"{roc:.2f}%", roc_signal)
            
            # Average True Range (ATR)
            if len(stock_data) >= 14:
                high_low = stock_data['High'] - stock_data['Low']
                high_close = np.abs(stock_data['High'] - stock_data['Close'].shift())
                low_close = np.abs(stock_data['Low'] - stock_data['Close'].shift())
                true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
                atr = true_range.rolling(window=14).mean().iloc[-1]
                st.metric("ATR (14)", f"${atr:.2f}", "Volatility Measure")
            
            # Beta calculation
            try:
                spy_data = yf.download("SPY", period=period_options[selected_period], progress=False)
                spy_returns = spy_data['Close'].pct_change().dropna()
                common_dates = returns.index.intersection(spy_returns.index)
                
                if len(common_dates) > 10:
                    stock_aligned = returns.loc[common_dates]
                    spy_aligned = spy_returns.loc[common_dates]
                    covariance = np.cov(stock_aligned, spy_aligned)[0][1]
                    spy_variance = np.var(spy_aligned)
                    beta = covariance / spy_variance
                    beta_signal = "🔥 High Risk" if beta > 1.5 else "🛡️ Low Risk" if beta < 0.5 else "📊 Market Risk"
                    st.metric("Beta (vs SPY)", f"{beta:.2f}", beta_signal)
                else:
                    st.metric("Beta", "N/A", "Insufficient Data")
            except:
                st.metric("Beta", "N/A", "Data Error")
        
        # Data table
        st.header("📋 Historical Data")
        
        # Prepare data for display
        display_data = stock_data.copy()
        display_data.index = display_data.index.strftime('%Y-%m-%d')
        display_data = display_data.round(2)
        
        # Add percentage change column
        display_data['Change %'] = ((display_data['Close'] - display_data['Close'].shift(1)) / display_data['Close'].shift(1) * 100).round(2)
        
        # Display options
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            rows_to_show = st.selectbox("Rows to display", [10, 25, 50, 100], index=1)
        
        with col2:
            sort_column = st.selectbox("Sort by", display_data.columns.tolist())
        
        with col3:
            sort_order = st.selectbox("Order", ["Descending", "Ascending"])
        
        # Sort data
        ascending = True if sort_order == "Ascending" else False
        display_data_sorted = display_data.sort_values(by=sort_column, ascending=ascending)
        
        # Show data table
        st.dataframe(
            display_data_sorted.head(rows_to_show),
            use_container_width=True,
            height=400
        )
        
        # Export functionality
        st.header("💾 Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV download
            csv_buffer = io.StringIO()
            display_data.to_csv(csv_buffer)
            csv_data = csv_buffer.getvalue()
            
            st.download_button(
                label="📥 Download as CSV",
                data=csv_data,
                file_name=f"{symbol}_stock_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # JSON download
            json_data = display_data.to_json(indent=2)
            
            st.download_button(
                label="📥 Download as JSON",
                data=json_data,
                file_name=f"{symbol}_stock_data_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )
    
    else:
        # Welcome message when no data is loaded
        st.markdown("""
        <div style='text-align: center; padding: 50px;'>
            <h2>🚀 Welcome to Professional Stock Analysis</h2>
            <p style='font-size: 18px; color: #CCCCCC;'>
                Enter a stock symbol in the sidebar to get started with comprehensive financial analysis.
            </p>
            <p style='color: #00D4AA;'>
                ✨ Features: Real-time data • Interactive charts • Technical analysis • Data export
            </p>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
