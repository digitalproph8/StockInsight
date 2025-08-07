import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class ChartGenerator:
    """Generates various types of interactive charts for stock data"""
    
    def __init__(self):
        # Define color scheme
        self.colors = {
            'primary': '#1E1E1E',
            'secondary': '#2D2D30',
            'accent': '#00D4AA',
            'text': '#FFFFFF',
            'secondary_text': '#CCCCCC',
            'success': '#4CAF50',
            'error': '#F44336',
            'up': '#4CAF50',
            'down': '#F44336'
        }
        
        # Chart layout template
        self.layout_template = {
            'plot_bgcolor': self.colors['primary'],
            'paper_bgcolor': self.colors['primary'],
            'font': {'color': self.colors['text'], 'family': 'Roboto'},
            'xaxis': {
                'gridcolor': self.colors['secondary'],
                'linecolor': self.colors['secondary_text'],
                'tickcolor': self.colors['secondary_text']
            },
            'yaxis': {
                'gridcolor': self.colors['secondary'],
                'linecolor': self.colors['secondary_text'],
                'tickcolor': self.colors['secondary_text']
            }
        }
    
    def create_line_chart(self, data, symbol, height=600):
        """
        Create a line chart for stock price
        
        Args:
            data (pd.DataFrame): Stock data with OHLCV columns
            symbol (str): Stock symbol
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Line chart
        """
        fig = go.Figure()
        
        # Add closing price line
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['Close'],
            mode='lines',
            name='Close Price',
            line=dict(color=self.colors['accent'], width=2),
            hovertemplate='<b>%{x}</b><br>Price: $%{y:.2f}<extra></extra>'
        ))
        
        # Add moving averages
        if len(data) >= 20:
            ma_20 = data['Close'].rolling(window=20).mean()
            fig.add_trace(go.Scatter(
                x=data.index,
                y=ma_20,
                mode='lines',
                name='20-Day MA',
                line=dict(color=self.colors['success'], width=1, dash='dash'),
                hovertemplate='<b>%{x}</b><br>20-Day MA: $%{y:.2f}<extra></extra>'
            ))
        
        if len(data) >= 50:
            ma_50 = data['Close'].rolling(window=50).mean()
            fig.add_trace(go.Scatter(
                x=data.index,
                y=ma_50,
                mode='lines',
                name='50-Day MA',
                line=dict(color=self.colors['error'], width=1, dash='dash'),
                hovertemplate='<b>%{x}</b><br>50-Day MA: $%{y:.2f}<extra></extra>'
            ))
        
        # Update layout
        fig.update_layout(
            title=f'{symbol} Stock Price',
            xaxis_title='Date',
            yaxis_title='Price ($)',
            height=height,
            **self.layout_template,
            showlegend=True,
            legend=dict(
                bgcolor='rgba(45, 45, 48, 0.8)',
                bordercolor=self.colors['secondary_text'],
                borderwidth=1
            )
        )
        
        return fig
    
    def create_candlestick_chart(self, data, symbol, height=600):
        """
        Create a candlestick chart for stock price
        
        Args:
            data (pd.DataFrame): Stock data with OHLCV columns
            symbol (str): Stock symbol
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Candlestick chart
        """
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=(f'{symbol} Candlestick Chart', 'Volume'),
            row_width=[0.2, 0.7]
        )
        
        # Add candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price',
                increasing_line_color=self.colors['success'],
                decreasing_line_color=self.colors['error']
            ),
            row=1, col=1
        )
        
        # Add volume bars
        colors = [self.colors['success'] if close >= open else self.colors['error'] 
                 for close, open in zip(data['Close'], data['Open'])]
        
        fig.add_trace(
            go.Bar(
                x=data.index,
                y=data['Volume'],
                name='Volume',
                marker_color=colors,
                opacity=0.7
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            height=height,
            **self.layout_template,
            xaxis_rangeslider_visible=False,
            showlegend=False
        )
        
        # Update y-axis labels
        fig.update_yaxes(title_text="Price ($)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)
        
        return fig
    
    def create_volume_chart(self, data, symbol, height=600):
        """
        Create a volume chart
        
        Args:
            data (pd.DataFrame): Stock data with OHLCV columns
            symbol (str): Stock symbol
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Volume chart
        """
        fig = go.Figure()
        
        # Color bars based on price movement
        colors = [self.colors['success'] if close >= open else self.colors['error'] 
                 for close, open in zip(data['Close'], data['Open'])]
        
        fig.add_trace(go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker_color=colors,
            hovertemplate='<b>%{x}</b><br>Volume: %{y:,.0f}<extra></extra>'
        ))
        
        # Add volume moving average
        if len(data) >= 20:
            volume_ma = data['Volume'].rolling(window=20).mean()
            fig.add_trace(go.Scatter(
                x=data.index,
                y=volume_ma,
                mode='lines',
                name='20-Day Volume MA',
                line=dict(color=self.colors['accent'], width=2),
                hovertemplate='<b>%{x}</b><br>Volume MA: %{y:,.0f}<extra></extra>'
            ))
        
        # Update layout
        fig.update_layout(
            title=f'{symbol} Trading Volume',
            xaxis_title='Date',
            yaxis_title='Volume',
            height=height,
            **self.layout_template,
            showlegend=True,
            legend=dict(
                bgcolor='rgba(45, 45, 48, 0.8)',
                bordercolor=self.colors['secondary_text'],
                borderwidth=1
            )
        )
        
        return fig
    
    def create_technical_indicators_chart(self, data, symbol, height=400):
        """
        Create a chart with technical indicators
        
        Args:
            data (pd.DataFrame): Stock data
            symbol (str): Stock symbol
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Technical indicators chart
        """
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('RSI', 'MACD'),
            row_heights=[0.5, 0.5]
        )
        
        # Calculate RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # Add RSI
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=rsi,
                mode='lines',
                name='RSI',
                line=dict(color=self.colors['accent'])
            ),
            row=1, col=1
        )
        
        # Add RSI overbought/oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color=self.colors['error'], row=1, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color=self.colors['success'], row=1, col=1)
        
        # Calculate MACD
        exp1 = data['Close'].ewm(span=12, adjust=False).mean()
        exp2 = data['Close'].ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        
        # Add MACD
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=macd,
                mode='lines',
                name='MACD',
                line=dict(color=self.colors['accent'])
            ),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=signal,
                mode='lines',
                name='Signal',
                line=dict(color=self.colors['error'])
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            height=height,
            **self.layout_template,
            showlegend=True
        )
        
        fig.update_yaxes(title_text="RSI", row=1, col=1)
        fig.update_yaxes(title_text="MACD", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)
        
        return fig
    
    def create_comparison_chart(self, watchlist_data, symbols, height=600):
        """
        Create a comparison chart for multiple stocks (normalized prices)
        
        Args:
            watchlist_data (dict): Dictionary of stock data for each symbol
            symbols (list): List of stock symbols to compare
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Comparison chart
        """
        fig = go.Figure()
        
        # Define colors for different stocks
        colors = [self.colors['accent'], self.colors['success'], self.colors['error'], 
                 '#FF9800', '#9C27B0', '#3F51B5', '#009688', '#795548']
        
        for i, symbol in enumerate(symbols):
            if symbol in watchlist_data:
                data = watchlist_data[symbol]
                
                # Normalize prices to percentage change from first day
                normalized_prices = ((data['Close'] / data['Close'].iloc[0]) - 1) * 100
                
                color = colors[i % len(colors)]
                
                fig.add_trace(go.Scatter(
                    x=data.index,
                    y=normalized_prices,
                    mode='lines',
                    name=symbol,
                    line=dict(color=color, width=2),
                    hovertemplate=f'<b>{symbol}</b><br>' +
                                 '%{x}<br>' +
                                 'Change: %{y:.2f}%<extra></extra>'
                ))
        
        # Update layout
        fig.update_layout(
            title='Stock Performance Comparison (Normalized)',
            xaxis_title='Date',
            yaxis_title='Percentage Change (%)',
            height=height,
            **self.layout_template,
            showlegend=True,
            legend=dict(
                bgcolor='rgba(45, 45, 48, 0.8)',
                bordercolor=self.colors['secondary_text'],
                borderwidth=1,
                x=0.02,
                y=0.98
            ),
            hovermode='x unified'
        )
        
        # Add horizontal line at 0%
        fig.add_hline(y=0, line_dash="dash", line_color=self.colors['secondary_text'], opacity=0.7)
        
        return fig
    
    def create_advanced_indicators_chart(self, data, symbol, indicators, height=800):
        """
        Create an advanced chart with multiple technical indicators
        
        Args:
            data (pd.DataFrame): Stock data
            symbol (str): Stock symbol
            indicators (list): List of indicators to display
            height (int): Chart height in pixels
        
        Returns:
            plotly.graph_objects.Figure: Advanced indicators chart
        """
        # Calculate number of subplots based on indicators
        num_plots = len(indicators) + 1  # +1 for price chart
        
        fig = make_subplots(
            rows=num_plots, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.02,
            subplot_titles=[f'{symbol} Price'] + indicators,
            row_heights=[0.4] + [0.6/len(indicators)] * len(indicators)
        )
        
        # Add price candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price',
                increasing_line_color=self.colors['success'],
                decreasing_line_color=self.colors['error']
            ),
            row=1, col=1
        )
        
        # Add Bollinger Bands if selected
        if 'Bollinger Bands' in indicators:
            bb_period = 20
            bb_std = 2
            sma = data['Close'].rolling(window=bb_period).mean()
            std = data['Close'].rolling(window=bb_period).std()
            bb_upper = sma + (std * bb_std)
            bb_lower = sma - (std * bb_std)
            
            fig.add_trace(
                go.Scatter(x=data.index, y=bb_upper, name='BB Upper', 
                          line=dict(color=self.colors['accent'], dash='dash'), opacity=0.7),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=bb_lower, name='BB Lower', 
                          line=dict(color=self.colors['accent'], dash='dash'), opacity=0.7, 
                          fill='tonexty', fillcolor='rgba(0, 212, 170, 0.1)'),
                row=1, col=1
            )
        
        # Add indicators to subplots
        current_row = 2
        
        for indicator in indicators:
            if indicator == "RSI":
                # Calculate RSI
                delta = data['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                
                fig.add_trace(
                    go.Scatter(x=data.index, y=rsi, name='RSI', 
                              line=dict(color=self.colors['accent'])),
                    row=current_row, col=1
                )
                fig.add_hline(y=70, line_dash="dash", line_color=self.colors['error'], 
                             row=current_row, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color=self.colors['success'], 
                             row=current_row, col=1)
                fig.update_yaxes(range=[0, 100], row=current_row, col=1)
                
            elif indicator == "MACD":
                # Calculate MACD
                exp1 = data['Close'].ewm(span=12, adjust=False).mean()
                exp2 = data['Close'].ewm(span=26, adjust=False).mean()
                macd = exp1 - exp2
                signal = macd.ewm(span=9, adjust=False).mean()
                histogram = macd - signal
                
                fig.add_trace(
                    go.Scatter(x=data.index, y=macd, name='MACD', 
                              line=dict(color=self.colors['accent'])),
                    row=current_row, col=1
                )
                fig.add_trace(
                    go.Scatter(x=data.index, y=signal, name='Signal', 
                              line=dict(color=self.colors['error'])),
                    row=current_row, col=1
                )
                fig.add_trace(
                    go.Bar(x=data.index, y=histogram, name='Histogram', 
                          marker_color=self.colors['secondary_text'], opacity=0.6),
                    row=current_row, col=1
                )
                
            elif indicator == "Stochastic":
                # Calculate Stochastic Oscillator
                k_period = 14
                d_period = 3
                low_min = data['Low'].rolling(window=k_period).min()
                high_max = data['High'].rolling(window=k_period).max()
                k_percent = 100 * ((data['Close'] - low_min) / (high_max - low_min))
                d_percent = k_percent.rolling(window=d_period).mean()
                
                fig.add_trace(
                    go.Scatter(x=data.index, y=k_percent, name='%K', 
                              line=dict(color=self.colors['accent'])),
                    row=current_row, col=1
                )
                fig.add_trace(
                    go.Scatter(x=data.index, y=d_percent, name='%D', 
                              line=dict(color=self.colors['error'])),
                    row=current_row, col=1
                )
                fig.add_hline(y=80, line_dash="dash", line_color=self.colors['error'], 
                             row=current_row, col=1)
                fig.add_hline(y=20, line_dash="dash", line_color=self.colors['success'], 
                             row=current_row, col=1)
                fig.update_yaxes(range=[0, 100], row=current_row, col=1)
                
            elif indicator == "Williams %R":
                # Calculate Williams %R
                period = 14
                high_max = data['High'].rolling(window=period).max()
                low_min = data['Low'].rolling(window=period).min()
                williams_r = -100 * ((high_max - data['Close']) / (high_max - low_min))
                
                fig.add_trace(
                    go.Scatter(x=data.index, y=williams_r, name='Williams %R', 
                              line=dict(color=self.colors['accent'])),
                    row=current_row, col=1
                )
                fig.add_hline(y=-20, line_dash="dash", line_color=self.colors['error'], 
                             row=current_row, col=1)
                fig.add_hline(y=-80, line_dash="dash", line_color=self.colors['success'], 
                             row=current_row, col=1)
                fig.update_yaxes(range=[-100, 0], row=current_row, col=1)
            
            if indicator != "Bollinger Bands":  # BB is added to price chart
                current_row += 1
        
        # Update layout
        fig.update_layout(
            height=height,
            **self.layout_template,
            showlegend=True,
            xaxis_rangeslider_visible=False
        )
        
        return fig
