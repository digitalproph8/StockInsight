import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime, timedelta
import numpy as np
import io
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
        
        # Stock symbol input
        symbol = st.text_input(
            "Enter Stock Symbol",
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
            options=["Line Chart", "Candlestick Chart", "Volume Chart"],
            index=0
        )
        
        # Fetch data button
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
        else:  # Volume Chart
            fig = chart_generator.create_volume_chart(stock_data, symbol)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Technical indicators
        st.header("📈 Technical Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Moving averages
            ma_20 = stock_data['Close'].rolling(window=20).mean().iloc[-1]
            ma_50 = stock_data['Close'].rolling(window=50).mean().iloc[-1]
            
            st.subheader("Moving Averages")
            st.write(f"**20-Day MA:** ${ma_20:.2f}")
            st.write(f"**50-Day MA:** ${ma_50:.2f}")
            
            # RSI calculation
            delta = stock_data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            st.subheader("RSI (14-day)")
            current_rsi = rsi.iloc[-1]
            st.write(f"**Current RSI:** {current_rsi:.2f}")
            
            if current_rsi > 70:
                st.write("🔴 **Overbought**")
            elif current_rsi < 30:
                st.write("🟢 **Oversold**")
            else:
                st.write("🟡 **Neutral**")
        
        with col2:
            # Volatility
            returns = stock_data['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252) * 100  # Annualized volatility
            
            st.subheader("Risk Metrics")
            st.write(f"**Volatility (Annual):** {volatility:.2f}%")
            
            # Beta calculation (using SPY as market proxy)
            try:
                spy_data = yf.download("SPY", period=period_options[selected_period], progress=False)
                spy_returns = spy_data['Close'].pct_change().dropna()
                
                # Align dates
                common_dates = returns.index.intersection(spy_returns.index)
                if len(common_dates) > 10:
                    stock_aligned = returns.loc[common_dates]
                    spy_aligned = spy_returns.loc[common_dates]
                    
                    covariance = np.cov(stock_aligned, spy_aligned)[0][1]
                    spy_variance = np.var(spy_aligned)
                    beta = covariance / spy_variance
                    
                    st.write(f"**Beta (vs SPY):** {beta:.2f}")
                else:
                    st.write("**Beta:** N/A")
            except:
                st.write("**Beta:** N/A")
        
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
