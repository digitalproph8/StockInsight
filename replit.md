# Professional Stock Analysis Dashboard

## Overview

This is a comprehensive Streamlit-based stock analysis dashboard featuring real-time financial data, multi-stock watchlist management, and AI-powered insights. The application provides live market status tracking, stock comparison tools, and intelligent analysis recommendations. Users can build personal watchlists, compare multiple stocks, and receive automated insights based on technical indicators and market data. The system integrates Yahoo Finance API for authentic financial data and implements professional dark theme styling.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web framework for rapid dashboard development
- **Layout**: Wide layout with expandable sidebar for controls and main content area for charts
- **Styling**: Custom CSS implementation with professional dark theme using a modular styling system
- **Session Management**: Streamlit session state for maintaining user selections and cached data across interactions

### Component Structure
- **Modular Design**: Separated into distinct utility modules for maintainability
  - `data_fetcher.py`: Handles all external API interactions and data processing
  - `chart_utils.py`: Generates interactive visualizations using Plotly
  - `styling.py`: Manages UI theming and custom CSS styling
- **Main Application**: `app.py` serves as the entry point and orchestrates all components

### Data Processing Layer
- **Data Source**: Yahoo Finance API through yfinance library for real-time stock data
- **Data Validation**: Error handling and data cleaning for missing or invalid stock symbols
- **Caching Strategy**: Session-based caching to reduce API calls and improve performance
- **Data Structure**: Pandas DataFrames for OHLCV (Open, High, Low, Close, Volume) data manipulation

### Visualization System
- **Chart Library**: Plotly for interactive financial charts with professional appearance
- **Chart Types**: Line charts for price trends with extensible architecture for additional chart types
- **Color Scheme**: Consistent dark theme with accent colors for professional financial analysis
- **Responsive Design**: Charts adapt to different screen sizes and maintain readability

### Error Handling
- **API Failures**: Graceful handling of network issues and invalid stock symbols
- **Data Validation**: Checks for required columns and empty datasets
- **User Feedback**: Clear error messages displayed through Streamlit's UI components

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the dashboard interface
- **Pandas**: Data manipulation and analysis for financial datasets
- **NumPy**: Numerical computations for data processing
- **Plotly**: Interactive charting library for financial visualizations

### Data Sources
- **Yahoo Finance API**: Primary data source accessed through yfinance library providing real-time and historical data
- **yfinance**: Python wrapper for Yahoo Finance API with live market status and company information

### New Features (August 2025)
- **Multi-Stock Watchlist**: Personal stock tracking with live price updates and trend indicators
- **Live Market Status**: Real-time market open/closed status and price change tracking
- **AI-Powered Insights**: Automated technical analysis with trend detection and risk assessment
- **Stock Comparison**: Normalized performance comparison charts for multiple stocks
- **Auto-Refresh**: Optional automatic data refresh functionality for live monitoring

### UI Components
- **Plotly Express & Graph Objects**: Advanced charting capabilities including comparison charts
- **Custom CSS**: Professional dark theme with live status indicators and color-coded price changes
- **Live Status Display**: Real-time price updates with trend arrows and market status badges

### Development Tools
- **datetime**: Time series data handling and market hours calculation
- **io**: Data input/output operations for CSV/JSON export functionality
- **time**: Auto-refresh timing for live data updates