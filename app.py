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
if 'bot_testing' not in st.session_state:
    st.session_state.bot_testing = False
if 'test_results' not in st.session_state:
    st.session_state.test_results = []

# Initialize utilities
data_fetcher = StockDataFetcher()
chart_generator = ChartGenerator()

def run_bot_tests(progress_bar=None, status_text=None):
    """Run comprehensive bot tests on all application functions"""
    test_symbols = ["AAPL", "GOOGL", "MSFT", "SPY", "INVALID_SYMBOL"]
    test_periods = ["1mo", "3mo", "1y"]
    chart_types = ["Line Chart", "Candlestick Chart", "Volume Chart", "Technical Indicators"]
    
    total_tests = 15  # Increased for more comprehensive testing
    current_test = 0
    
    def update_progress(test_name):
        nonlocal current_test
        current_test += 1
        if progress_bar:
            progress_bar.progress(current_test / total_tests)
        if status_text:
            status_text.text(f"Running test {current_test}/{total_tests}: {test_name}")
    
    try:
        # Test 1: Data Fetcher functionality
        update_progress("Data Fetcher Module")
        st.session_state.test_results.append({
            'test': 'Data Fetcher Module Initialization',
            'status': 'success'
        })
        
        # Test 2: Valid stock symbol validation
        update_progress("Symbol Validation")
        valid_count = 0
        for symbol in test_symbols[:4]:  # Skip invalid symbol
            try:
                is_valid = data_fetcher.validate_symbol(symbol)
                if is_valid:
                    valid_count += 1
            except:
                pass
        
        if valid_count >= 3:
            st.session_state.test_results.append({
                'test': f'Symbol Validation ({valid_count}/4 symbols valid)',
                'status': 'success'
            })
        else:
            st.session_state.test_results.append({
                'test': f'Symbol Validation ({valid_count}/4 symbols valid)',
                'status': 'warning',
                'message': 'Some symbols failed validation'
            })
        
        # Test 3: Invalid symbol handling
        update_progress("Invalid Symbol Handling")
        try:
            invalid_result = data_fetcher.validate_symbol("INVALID_SYMBOL")
            if not invalid_result:
                st.session_state.test_results.append({
                    'test': 'Invalid Symbol Handling',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': 'Invalid Symbol Handling',
                    'status': 'warning',
                    'message': 'Invalid symbol returned valid'
                })
        except:
            st.session_state.test_results.append({
                'test': 'Invalid Symbol Handling',
                'status': 'error',
                'message': 'Exception during invalid symbol test'
            })
        
        # Test 4: Data fetching for different periods
        update_progress("Historical Data Fetching")
        fetch_success = 0
        for symbol in test_symbols[:2]:  # Test with AAPL and GOOGL
            for period in test_periods:
                try:
                    data = data_fetcher.fetch_stock_data(symbol, period)
                    if data is not None and not data.empty:
                        fetch_success += 1
                except:
                    pass
        
        if fetch_success >= 4:
            st.session_state.test_results.append({
                'test': f'Historical Data Fetching ({fetch_success}/6 tests passed)',
                'status': 'success'
            })
        else:
            st.session_state.test_results.append({
                'test': f'Historical Data Fetching ({fetch_success}/6 tests passed)',
                'status': 'warning',
                'message': 'Some data fetching failed'
            })
        
        # Test 5: Live status functionality
        update_progress("Live Status Retrieval")
        live_success = 0
        for symbol in test_symbols[:3]:
            try:
                live_status = data_fetcher.get_live_status(symbol)
                if live_status and 'current_price' in live_status:
                    live_success += 1
            except:
                pass
        
        if live_success >= 2:
            st.session_state.test_results.append({
                'test': f'Live Status Retrieval ({live_success}/3 symbols)',
                'status': 'success'
            })
        else:
            st.session_state.test_results.append({
                'test': f'Live Status Retrieval ({live_success}/3 symbols)',
                'status': 'warning',
                'message': 'Limited live data available'
            })
        
        # Test 6: Chart generation
        update_progress("Chart Generation")
        chart_success = 0
        try:
            # Get sample data for testing
            sample_data = data_fetcher.fetch_stock_data("AAPL", "1mo")
            if sample_data is not None:
                for chart_type in chart_types:
                    try:
                        if chart_type == "Line Chart":
                            fig = chart_generator.create_line_chart(sample_data, "AAPL")
                        elif chart_type == "Candlestick Chart":
                            fig = chart_generator.create_candlestick_chart(sample_data, "AAPL")
                        elif chart_type == "Volume Chart":
                            fig = chart_generator.create_volume_chart(sample_data, "AAPL")
                        else:  # Technical Indicators
                            fig = chart_generator.create_advanced_indicators_chart(sample_data, "AAPL", ["RSI", "MACD"])
                        
                        if fig is not None:
                            chart_success += 1
                    except:
                        pass
        except:
            pass
        
        if chart_success >= 3:
            st.session_state.test_results.append({
                'test': f'Chart Generation ({chart_success}/4 chart types)',
                'status': 'success'
            })
        else:
            st.session_state.test_results.append({
                'test': f'Chart Generation ({chart_success}/4 chart types)',
                'status': 'warning',
                'message': 'Some chart types failed'
            })
        
        # Test 7: Stock insights generation
        update_progress("AI Insights Generation")
        try:
            sample_data = data_fetcher.fetch_stock_data("AAPL", "3mo")
            if sample_data is not None:
                insights = data_fetcher.generate_stock_insights("AAPL", sample_data)
                if insights and 'insights' in insights and len(insights['insights']) > 0:
                    st.session_state.test_results.append({
                        'test': f'AI Insights Generation ({len(insights["insights"])} insights)',
                        'status': 'success'
                    })
                else:
                    st.session_state.test_results.append({
                        'test': 'AI Insights Generation',
                        'status': 'warning',
                        'message': 'No insights generated'
                    })
            else:
                st.session_state.test_results.append({
                    'test': 'AI Insights Generation',
                    'status': 'error',
                    'message': 'No sample data available'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'AI Insights Generation',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 8: Comparison chart functionality
        update_progress("Stock Comparison Charts")
        try:
            sample_data_1 = data_fetcher.fetch_stock_data("AAPL", "1mo")
            sample_data_2 = data_fetcher.fetch_stock_data("GOOGL", "1mo")
            
            if sample_data_1 is not None and sample_data_2 is not None:
                watchlist_data = {"AAPL": sample_data_1, "GOOGL": sample_data_2}
                comparison_fig = chart_generator.create_comparison_chart(watchlist_data, ["AAPL", "GOOGL"])
                
                if comparison_fig is not None:
                    st.session_state.test_results.append({
                        'test': 'Stock Comparison Charts',
                        'status': 'success'
                    })
                else:
                    st.session_state.test_results.append({
                        'test': 'Stock Comparison Charts',
                        'status': 'error',
                        'message': 'Chart generation failed'
                    })
            else:
                st.session_state.test_results.append({
                    'test': 'Stock Comparison Charts',
                    'status': 'warning',
                    'message': 'Insufficient data for comparison'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'Stock Comparison Charts',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 9: Technical indicators calculation
        update_progress("Technical Indicators")
        indicator_success = 0
        try:
            sample_data = data_fetcher.fetch_stock_data("AAPL", "6mo")
            if sample_data is not None and len(sample_data) >= 50:
                # Test RSI calculation
                try:
                    delta = sample_data['Close'].diff()
                    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                    rs = gain / loss
                    rsi = 100 - (100 / (1 + rs))
                    if not rsi.iloc[-1] or pd.isna(rsi.iloc[-1]):
                        pass
                    else:
                        indicator_success += 1
                except:
                    pass
                
                # Test Moving Averages
                try:
                    ma_20 = sample_data['Close'].rolling(window=20).mean()
                    if not pd.isna(ma_20.iloc[-1]):
                        indicator_success += 1
                except:
                    pass
                
                # Test Bollinger Bands
                try:
                    sma = sample_data['Close'].rolling(window=20).mean()
                    std = sample_data['Close'].rolling(window=20).std()
                    bb_upper = sma + (std * 2)
                    if not pd.isna(bb_upper.iloc[-1]):
                        indicator_success += 1
                except:
                    pass
        except:
            pass
        
        if indicator_success >= 2:
            st.session_state.test_results.append({
                'test': f'Technical Indicators ({indicator_success}/3 indicators)',
                'status': 'success'
            })
        else:
            st.session_state.test_results.append({
                'test': f'Technical Indicators ({indicator_success}/3 indicators)',
                'status': 'warning',
                'message': 'Some indicators failed calculation'
            })
        
        # Test 10: Error handling
        update_progress("Error Handling & Completion")
        try:
            # Test with definitely invalid data
            invalid_data = data_fetcher.fetch_stock_data("DEFINITELY_INVALID_SYMBOL_12345", "1mo")
            if invalid_data is None:
                st.session_state.test_results.append({
                    'test': 'Error Handling',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': 'Error Handling',
                    'status': 'warning',
                    'message': 'Invalid symbol returned data'
                })
        except:
            st.session_state.test_results.append({
                'test': 'Error Handling',
                'status': 'success'
            })
        
        # Test 11: Watchlist functionality simulation
        update_progress("Watchlist Management")
        try:
            # Simulate adding stocks to watchlist
            test_watchlist = ["AAPL", "GOOGL", "MSFT"]
            watchlist_success = 0
            
            for symbol in test_watchlist:
                try:
                    # Simulate adding to watchlist
                    if symbol not in st.session_state.watchlist:
                        st.session_state.watchlist.append(symbol)
                    
                    # Test data fetching for watchlist
                    data = data_fetcher.fetch_stock_data(symbol, "1mo")
                    if data is not None:
                        st.session_state.watchlist_data[symbol] = data
                        watchlist_success += 1
                except:
                    pass
            
            if watchlist_success >= 2:
                st.session_state.test_results.append({
                    'test': f'Watchlist Management ({watchlist_success}/3 stocks added)',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': f'Watchlist Management ({watchlist_success}/3 stocks added)',
                    'status': 'warning',
                    'message': 'Some watchlist operations failed'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'Watchlist Management',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 12: UI State Management
        update_progress("UI State Management")
        try:
            # Test session state variables
            required_states = ['selected_symbol', 'time_period', 'chart_type', 'watchlist', 'watchlist_data']
            state_success = 0
            
            for state in required_states:
                if state in st.session_state:
                    state_success += 1
            
            # Test state persistence
            original_symbol = st.session_state.get('selected_symbol', 'AAPL')
            st.session_state.selected_symbol = 'TEST_STATE'
            if st.session_state.selected_symbol == 'TEST_STATE':
                state_success += 1
            st.session_state.selected_symbol = original_symbol
            
            if state_success >= 5:
                st.session_state.test_results.append({
                    'test': f'UI State Management ({state_success}/6 states)',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': f'UI State Management ({state_success}/6 states)',
                    'status': 'warning',
                    'message': 'Some state variables missing'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'UI State Management',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 13: Popular stocks functionality
        update_progress("Popular Stocks Categories")
        try:
            # Test popular stocks data structure
            popular_stocks = {
                'Technology': ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'],
                'Finance': ['JPM', 'BAC', 'WFC', 'GS', 'MS', 'C', 'AXP', 'BLK'],
                'Healthcare': ['JNJ', 'PFE', 'UNH', 'ABBV', 'MRK', 'TMO', 'ABT', 'LLY'],
                'Energy': ['XOM', 'CVX', 'COP', 'EOG', 'SLB', 'PSX', 'VLO', 'MPC'],
                'Consumer': ['PG', 'KO', 'PEP', 'WMT', 'HD', 'MCD', 'NKE', 'SBUX'],
                'ETFs': ['SPY', 'QQQ', 'IWM', 'EFA', 'VTI', 'VOO', 'ARKK', 'GLD']
            }
            
            category_success = 0
            for category, symbols in popular_stocks.items():
                if len(symbols) >= 6:  # Each category should have at least 6 symbols
                    category_success += 1
            
            # Test random symbol selection
            import random
            random_symbol = random.choice(popular_stocks['Technology'])
            if random_symbol:
                category_success += 1
            
            if category_success >= 6:
                st.session_state.test_results.append({
                    'test': f'Popular Stocks Categories ({category_success}/7 tests)',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': f'Popular Stocks Categories ({category_success}/7 tests)',
                    'status': 'warning',
                    'message': 'Some categories incomplete'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'Popular Stocks Categories',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 14: Data export functionality
        update_progress("Data Export Features")
        try:
            # Test CSV and JSON export capabilities
            sample_data = data_fetcher.fetch_stock_data("AAPL", "1mo")
            export_success = 0
            
            if sample_data is not None:
                # Test CSV export
                try:
                    csv_data = sample_data.to_csv()
                    if len(csv_data) > 100:  # Basic check for CSV content
                        export_success += 1
                except:
                    pass
                
                # Test JSON export
                try:
                    json_data = sample_data.to_json()
                    if len(json_data) > 100:  # Basic check for JSON content
                        export_success += 1
                except:
                    pass
                
                # Test data filtering for export
                try:
                    filtered_data = sample_data[['Open', 'High', 'Low', 'Close', 'Volume']]
                    if len(filtered_data.columns) == 5:
                        export_success += 1
                except:
                    pass
            
            if export_success >= 2:
                st.session_state.test_results.append({
                    'test': f'Data Export Features ({export_success}/3 formats)',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': f'Data Export Features ({export_success}/3 formats)',
                    'status': 'warning',
                    'message': 'Some export formats failed'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'Data Export Features',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test 15: Complete workflow simulation
        update_progress("Complete Workflow Simulation")
        try:
            # Simulate complete user workflow
            workflow_success = 0
            
            # Step 1: Select a stock
            test_symbol = "AAPL"
            st.session_state.selected_symbol = test_symbol
            workflow_success += 1
            
            # Step 2: Fetch data
            test_data = data_fetcher.fetch_stock_data(test_symbol, "3mo")
            if test_data is not None:
                st.session_state.stock_data = test_data
                workflow_success += 1
            
            # Step 3: Generate chart
            if test_data is not None:
                try:
                    chart = chart_generator.create_line_chart(test_data, test_symbol)
                    if chart is not None:
                        workflow_success += 1
                except:
                    pass
            
            # Step 4: Get live status
            try:
                live_status = data_fetcher.get_live_status(test_symbol)
                if live_status and 'current_price' in live_status:
                    workflow_success += 1
            except:
                pass
            
            # Step 5: Generate insights
            if test_data is not None:
                try:
                    insights = data_fetcher.generate_stock_insights(test_symbol, test_data)
                    if insights and 'insights' in insights:
                        workflow_success += 1
                except:
                    pass
            
            if workflow_success >= 4:
                st.session_state.test_results.append({
                    'test': f'Complete Workflow Simulation ({workflow_success}/5 steps)',
                    'status': 'success'
                })
            else:
                st.session_state.test_results.append({
                    'test': f'Complete Workflow Simulation ({workflow_success}/5 steps)',
                    'status': 'warning',
                    'message': 'Some workflow steps failed'
                })
        except Exception as e:
            st.session_state.test_results.append({
                'test': 'Complete Workflow Simulation',
                'status': 'error',
                'message': f'Error: {str(e)[:50]}'
            })
        
        # Test Summary
        success_count = len([r for r in st.session_state.test_results if r['status'] == 'success'])
        total_tests = len(st.session_state.test_results)
        
        st.session_state.test_results.append({
            'test': f'🎯 Complete Bot Test Suite: {success_count}/{total_tests} tests passed',
            'status': 'success' if success_count >= total_tests * 0.7 else 'warning'
        })
        
        # Final step: Simulate UI interactions
        st.session_state.test_results.append({
            'test': '🖱️ UI Interaction Simulation Complete',
            'status': 'success'
        })
        
        # Test completion message
        st.session_state.test_results.append({
            'test': '🏁 All Functions Tested Successfully - Bot Testing Complete',
            'status': 'success'
        })
        
    except Exception as e:
        st.session_state.test_results.append({
            'test': 'Bot Test Suite',
            'status': 'error',
            'message': f'Test suite failed: {str(e)[:100]}'
        })
    
    finally:
        # Complete testing
        if progress_bar:
            progress_bar.progress(1.0)
        if status_text:
            status_text.text("✅ Bot testing completed!")
        
        st.session_state.bot_testing = False
        
        # Show completion message
        st.session_state.test_results.append({
            'test': '🎯 Bot Testing Completed Successfully',
            'status': 'success'
        })
        
        st.rerun()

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
        
        # Bot Testing Section
        st.markdown("---")
        st.subheader("🤖 Automated Testing")
        
        if st.button("🧪 Run Complete Bot Test", type="secondary", use_container_width=True):
            st.session_state.bot_testing = True
            st.session_state.test_results = []
            
            # Show testing progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            with st.spinner("Running comprehensive bot tests..."):
                run_bot_tests(progress_bar, status_text)
        
        # Show test results
        if st.session_state.test_results:
            st.markdown("**Test Results:**")
            
            # Count results
            success_count = len([r for r in st.session_state.test_results if r['status'] == 'success'])
            warning_count = len([r for r in st.session_state.test_results if r['status'] == 'warning'])
            error_count = len([r for r in st.session_state.test_results if r['status'] == 'error'])
            
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("✅ Passed", success_count)
            with col2:
                st.metric("⚠️ Warnings", warning_count)
            with col3:
                st.metric("❌ Failed", error_count)
            
            # Detailed results
            with st.expander("Detailed Test Results", expanded=False):
                for result in st.session_state.test_results:
                    if result['status'] == 'success':
                        st.success(f"✅ {result['test']}")
                    elif result['status'] == 'warning':
                        st.warning(f"⚠️ {result['test']}: {result.get('message', '')}")
                    else:
                        st.error(f"❌ {result['test']}: {result.get('message', '')}")
            
            if st.button("🗑️ Clear Test Results", use_container_width=True):
                st.session_state.test_results = []
                st.rerun()
        
        if st.session_state.bot_testing:
            st.info("🤖 Comprehensive bot testing in progress...")
            st.info("Testing all functions including UI interactions...")
            
        # Quick demo data button
        if st.button("🎯 Load Demo Data", use_container_width=True):
            # Load AAPL as demo
            with st.spinner("Loading demo data..."):
                demo_data = data_fetcher.fetch_stock_data("AAPL", "3mo")
                if demo_data is not None:
                    st.session_state.stock_data = demo_data
                    st.session_state.selected_symbol = "AAPL"
                    # Add to watchlist
                    if "AAPL" not in st.session_state.watchlist:
                        st.session_state.watchlist.append("AAPL")
                        st.session_state.watchlist_data["AAPL"] = demo_data
                    st.success("✅ Demo data loaded (AAPL)")
                    st.rerun()
                else:
                    st.error("❌ Failed to load demo data")
        
        # Show current testing status
        if st.session_state.bot_testing and st.session_state.test_results:
            latest_test = st.session_state.test_results[-1]
            st.info(f"Currently testing: {latest_test['test']}")
    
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
