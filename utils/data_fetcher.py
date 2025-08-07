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
