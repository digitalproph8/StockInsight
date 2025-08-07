import yfinance as yf
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

class StockDataFetcher:
    """Handles all stock data fetching operations using Yahoo Finance API"""
    
    def __init__(self):
        pass
    
    def fetch_stock_data(self, symbol, period="1y"):
        """
        Fetch stock data for a given symbol and time period
        
        Args:
            symbol (str): Stock symbol (e.g., 'AAPL')
            period (str): Time period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y')
        
        Returns:
            pandas.DataFrame: Stock data with OHLCV columns
        """
        try:
            # Create ticker object
            ticker = yf.Ticker(symbol)
            
            # Fetch historical data
            data = ticker.history(period=period)
            
            if data.empty:
                return None
            
            # Clean the data
            data = data.dropna()
            
            # Ensure we have the required columns
            required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in data.columns for col in required_columns):
                return None
            
            return data
            
        except Exception as e:
            st.error(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    def get_stock_info(self, symbol):
        """
        Get detailed stock information
        
        Args:
            symbol (str): Stock symbol
        
        Returns:
            dict: Stock information
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            return info
        except Exception as e:
            st.error(f"Error fetching info for {symbol}: {str(e)}")
            return None
    
    def get_real_time_price(self, symbol):
        """
        Get real-time stock price
        
        Args:
            symbol (str): Stock symbol
        
        Returns:
            float: Current stock price
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d", interval="1m")
            if not data.empty:
                return data['Close'].iloc[-1]
            return None
        except Exception as e:
            st.error(f"Error fetching real-time price for {symbol}: {str(e)}")
            return None
    
    def validate_symbol(self, symbol):
        """
        Validate if a stock symbol exists
        
        Args:
            symbol (str): Stock symbol
        
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d")
            return not data.empty
        except:
            return False
    
    def get_live_status(self, symbol):
        """
        Get live status and market information for a stock
        
        Args:
            symbol (str): Stock symbol
        
        Returns:
            dict: Live status information
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get real-time data
            live_data = ticker.history(period="1d", interval="1m")
            
            if live_data.empty:
                return None
            
            current_price = live_data['Close'].iloc[-1]
            prev_close = info.get('previousClose', current_price)
            
            # Calculate change
            price_change = current_price - prev_close
            price_change_pct = (price_change / prev_close * 100) if prev_close != 0 else 0
            
            # Determine market status
            market_status = self._get_market_status()
            
            # Determine trend
            if len(live_data) >= 10:
                recent_prices = live_data['Close'].tail(10)
                trend = "📈 Bullish" if recent_prices.iloc[-1] > recent_prices.iloc[0] else "📉 Bearish"
            else:
                trend = "➡️ Neutral"
            
            return {
                'symbol': symbol,
                'current_price': current_price,
                'price_change': price_change,
                'price_change_pct': price_change_pct,
                'volume': live_data['Volume'].iloc[-1],
                'market_status': market_status,
                'trend': trend,
                'last_updated': datetime.now().strftime('%H:%M:%S'),
                'company_name': info.get('longName', symbol)
            }
            
        except Exception as e:
            return None
    
    def _get_market_status(self):
        """
        Determine if market is open or closed
        
        Returns:
            str: Market status
        """
        now = datetime.now()
        weekday = now.weekday()
        hour = now.hour
        
        # Simple market hours check (US markets)
        if weekday < 5 and 9 <= hour <= 16:  # Monday-Friday, 9 AM - 4 PM
            return "🟢 Market Open"
        else:
            return "🔴 Market Closed"
    
    def generate_stock_insights(self, symbol, stock_data):
        """
        Generate insights and analysis for a stock
        
        Args:
            symbol (str): Stock symbol
            stock_data (pd.DataFrame): Historical stock data
        
        Returns:
            dict: Stock insights and recommendations
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            insights = {
                'symbol': symbol,
                'company_name': info.get('longName', symbol),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'insights': []
            }
            
            # Technical analysis insights
            current_price = stock_data['Close'].iloc[-1]
            
            # Moving averages
            if len(stock_data) >= 50:
                ma_20 = stock_data['Close'].rolling(window=20).mean().iloc[-1]
                ma_50 = stock_data['Close'].rolling(window=50).mean().iloc[-1]
                
                if current_price > ma_20 > ma_50:
                    insights['insights'].append("🚀 Strong uptrend - Price above both 20-day and 50-day moving averages")
                elif current_price < ma_20 < ma_50:
                    insights['insights'].append("⚠️ Downtrend - Price below both moving averages")
                else:
                    insights['insights'].append("📊 Mixed signals from moving averages")
            
            # Volume analysis
            avg_volume = stock_data['Volume'].rolling(window=20).mean().iloc[-1]
            current_volume = stock_data['Volume'].iloc[-1]
            
            if current_volume > avg_volume * 1.5:
                insights['insights'].append("📈 High volume activity - Increased investor interest")
            elif current_volume < avg_volume * 0.5:
                insights['insights'].append("📉 Low volume - Limited trading activity")
            
            # Price momentum
            if len(stock_data) >= 5:
                recent_return = ((current_price - stock_data['Close'].iloc[-6]) / stock_data['Close'].iloc[-6] * 100)
                if recent_return > 5:
                    insights['insights'].append("🔥 Strong momentum - Up significantly this week")
                elif recent_return < -5:
                    insights['insights'].append("❄️ Weak momentum - Down significantly this week")
            
            # Volatility insight
            returns = stock_data['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252) * 100
            
            if volatility > 30:
                insights['insights'].append("⚡ High volatility - Expect significant price swings")
            elif volatility < 15:
                insights['insights'].append("🧘 Low volatility - Relatively stable price movements")
            
            # Support/Resistance levels
            high_52w = stock_data['High'].max()
            low_52w = stock_data['Low'].min()
            
            if current_price > high_52w * 0.95:
                insights['insights'].append("🎯 Near 52-week high - Potential resistance level")
            elif current_price < low_52w * 1.05:
                insights['insights'].append("🛡️ Near 52-week low - Potential support level")
            
            # Risk assessment
            if insights['pe_ratio'] and insights['pe_ratio'] > 25:
                insights['insights'].append("💰 High P/E ratio - May be overvalued")
            elif insights['pe_ratio'] and insights['pe_ratio'] < 15:
                insights['insights'].append("💎 Low P/E ratio - Potentially undervalued")
            
            return insights
            
        except Exception as e:
            return {
                'symbol': symbol,
                'company_name': symbol,
                'insights': ["❌ Unable to generate insights - Data unavailable"]
            }
