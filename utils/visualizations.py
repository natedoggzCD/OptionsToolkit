import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class OptionsVisualizer:
    """Handles all visualization creation for the options analysis app"""
    
    def __init__(self):
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e', 
            'success': '#2ca02c',
            'danger': '#d62728',
            'warning': '#ff7f0e',
            'info': '#17a2b8'
        }
    
    def create_price_chart(self, hist_data, ticker):
        """Create interactive price chart with volume"""
        if hist_data.empty:
            return go.Figure().add_annotation(text="No historical data available", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        # Create subplots with secondary y-axis
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=(f'{ticker} Price History', 'Volume'),
            row_width=[0.7, 0.3]
        )
        
        # Add candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=hist_data.index,
                open=hist_data['Open'],
                high=hist_data['High'],
                low=hist_data['Low'],
                close=hist_data['Close'],
                name='Price',
                increasing_line_color=self.colors['success'],
                decreasing_line_color=self.colors['danger']
            ),
            row=1, col=1
        )
        
        # Add volume bars
        fig.add_trace(
            go.Bar(
                x=hist_data.index,
                y=hist_data['Volume'],
                name='Volume',
                marker_color=self.colors['primary'],
                opacity=0.7
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            title=f'{ticker} Price and Volume Analysis',
            xaxis_rangeslider_visible=False,
            height=600,
            showlegend=True
        )
        
        fig.update_yaxes(title_text="Price ($)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        
        return fig
    
    def create_options_chain_chart(self, options_data):
        """Create interactive options chain visualization with click events"""
        if options_data['calls'].empty and options_data['puts'].empty:
            return go.Figure().add_annotation(text="No options data available", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Calls Volume', 'Puts Volume'),
            specs=[[{'secondary_y': True}, {'secondary_y': True}]]
        )
        
        # Process calls data
        if not options_data['calls'].empty:
            calls_df = options_data['calls'].copy()
            
            # Group by strike and sum volume
            calls_grouped = calls_df.groupby('strike').agg({
                'volume': 'sum',
                'openInterest': 'sum',
                'lastPrice': 'mean',
                'expiration': 'first',
                'contractSymbol': 'first'
            }).reset_index()
            
            # Create hover text with contract details
            hover_text = []
            for _, row in calls_grouped.iterrows():
                hover_text.append(
                    f"Strike: ${row['strike']:.2f}<br>" +
                    f"Volume: {row['volume']:,.0f}<br>" +
                    f"Open Interest: {row['openInterest']:,.0f}<br>" +
                    f"Last Price: ${row['lastPrice']:.2f}<br>" +
                    f"Expiration: {row['expiration']}<br>" +
                    f"<b>Click to see 14-day price history</b>"
                )
            
            fig.add_trace(
                go.Bar(
                    x=calls_grouped['strike'],
                    y=calls_grouped['volume'],
                    name='Calls Volume',
                    marker_color=self.colors['success'],
                    opacity=0.7,
                    hovertext=hover_text,
                    hoverinfo='text',
                    customdata=calls_grouped[['strike', 'expiration']].values
                ),
                row=1, col=1
            )
        
        # Process puts data
        if not options_data['puts'].empty:
            puts_df = options_data['puts'].copy()
            
            # Group by strike and sum volume
            puts_grouped = puts_df.groupby('strike').agg({
                'volume': 'sum',
                'openInterest': 'sum',
                'lastPrice': 'mean',
                'expiration': 'first',
                'contractSymbol': 'first'
            }).reset_index()
            
            # Create hover text with contract details
            hover_text = []
            for _, row in puts_grouped.iterrows():
                hover_text.append(
                    f"Strike: ${row['strike']:.2f}<br>" +
                    f"Volume: {row['volume']:,.0f}<br>" +
                    f"Open Interest: {row['openInterest']:,.0f}<br>" +
                    f"Last Price: ${row['lastPrice']:.2f}<br>" +
                    f"Expiration: {row['expiration']}<br>" +
                    f"<b>Click to see 14-day price history</b>"
                )
            
            fig.add_trace(
                go.Bar(
                    x=puts_grouped['strike'],
                    y=puts_grouped['volume'],
                    name='Puts Volume',
                    marker_color=self.colors['danger'],
                    opacity=0.7,
                    hovertext=hover_text,
                    hoverinfo='text',
                    customdata=puts_grouped[['strike', 'expiration']].values
                ),
                row=1, col=2
            )
        
        fig.update_layout(
            title='Options Chain Volume by Strike Price (Click any bar for 14-day history)',
            height=500,
            showlegend=True,
            clickmode='event+select'
        )
        
        fig.update_xaxes(title_text="Strike Price", row=1, col=1)
        fig.update_xaxes(title_text="Strike Price", row=1, col=2)
        fig.update_yaxes(title_text="Volume", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=1, col=2)
        
        return fig
    
    def create_pnl_diagram(self, top_options, current_price):
        """Create profit/loss diagram for top options"""
        if not top_options['calls'] and not top_options['puts']:
            return go.Figure().add_annotation(text="No options data available for P&L analysis", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = go.Figure()
        
        # Create price range around current price
        price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Plot P&L for top call options
        for i, call_option in enumerate(top_options['calls'][:2]):  # Limit to 2 for clarity
            strike = call_option.get('strike', 0)
            premium = call_option.get('lastPrice', 0)
            
            if strike > 0 and premium > 0:
                # Calculate P&L for long call
                pnl = np.maximum(price_range - strike, 0) - premium
                
                fig.add_trace(
                    go.Scatter(
                        x=price_range,
                        y=pnl,
                        mode='lines',
                        name=f'Long Call ${strike}',
                        line=dict(color=self.colors['success'], width=2)
                    )
                )
        
        # Plot P&L for top put options
        for i, put_option in enumerate(top_options['puts'][:2]):  # Limit to 2 for clarity
            strike = put_option.get('strike', 0)
            premium = put_option.get('lastPrice', 0)
            
            if strike > 0 and premium > 0:
                # Calculate P&L for long put
                pnl = np.maximum(strike - price_range, 0) - premium
                
                fig.add_trace(
                    go.Scatter(
                        x=price_range,
                        y=pnl,
                        mode='lines',
                        name=f'Long Put ${strike}',
                        line=dict(color=self.colors['danger'], width=2)
                    )
                )
        
        # Add zero line
        fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Break-even")
        
        # Add current price line
        fig.add_vline(x=current_price, line_dash="dot", line_color="blue", 
                     annotation_text=f"Current Price: ${current_price:.2f}")
        
        fig.update_layout(
            title='Profit/Loss Diagram at Expiration',
            xaxis_title='Stock Price ($)',
            yaxis_title='Profit/Loss ($)',
            height=500,
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    def create_volatility_surface(self, options_data):
        """Create 3D volatility surface (if enough data available)"""
        # This would require more complex data processing
        # For now, return a simple 2D IV chart
        return self.create_iv_chart(options_data)
    
    def create_iv_chart(self, options_data):
        """Create implied volatility chart by strike"""
        if options_data['calls'].empty and options_data['puts'].empty:
            return go.Figure().add_annotation(text="No options data available for IV analysis", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = go.Figure()
        
        # Plot IV for calls
        if not options_data['calls'].empty and 'impliedVolatility' in options_data['calls'].columns:
            calls_df = options_data['calls'].copy()
            calls_grouped = calls_df.groupby('strike')['impliedVolatility'].mean().reset_index()
            
            fig.add_trace(
                go.Scatter(
                    x=calls_grouped['strike'],
                    y=calls_grouped['impliedVolatility'] * 100,
                    mode='lines+markers',
                    name='Calls IV',
                    line=dict(color=self.colors['success'], width=2),
                    marker=dict(size=6)
                )
            )
        
        # Plot IV for puts
        if not options_data['puts'].empty and 'impliedVolatility' in options_data['puts'].columns:
            puts_df = options_data['puts'].copy()
            puts_grouped = puts_df.groupby('strike')['impliedVolatility'].mean().reset_index()
            
            fig.add_trace(
                go.Scatter(
                    x=puts_grouped['strike'],
                    y=puts_grouped['impliedVolatility'] * 100,
                    mode='lines+markers',
                    name='Puts IV',
                    line=dict(color=self.colors['danger'], width=2),
                    marker=dict(size=6)
                )
            )
        
        fig.update_layout(
            title='Implied Volatility by Strike Price',
            xaxis_title='Strike Price ($)',
            yaxis_title='Implied Volatility (%)',
            height=400,
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    def create_option_history_chart(self, historical_data, ticker, strike, option_type, expiration):
        """Create 14-day historical price chart for a specific option"""
        if historical_data.empty:
            return go.Figure().add_annotation(
                text="No historical data available for this option",
                xref="paper", yref="paper", x=0.5, y=0.5
            )
        
        fig = go.Figure()
        
        dates = historical_data.index
        open_prices = historical_data['Open']
        high_prices = historical_data['High']
        low_prices = historical_data['Low']
        close_prices = historical_data['Close']
        
        # Add lines for OHLC
        fig.add_trace(go.Scatter(
            x=dates, y=open_prices,
            mode='lines+markers',
            name='Open',
            line=dict(color='blue', width=2),
            marker=dict(size=6),
            text=[f'${p:.2f}' for p in open_prices],
            textposition='top center'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=high_prices,
            mode='lines+markers',
            name='High',
            line=dict(color='green', width=2),
            marker=dict(size=6),
            text=[f'${p:.2f}' for p in high_prices],
            textposition='top center'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=low_prices,
            mode='lines+markers',
            name='Low',
            line=dict(color='red', width=2),
            marker=dict(size=6),
            text=[f'${p:.2f}' for p in low_prices],
            textposition='bottom center'
        ))
        
        fig.add_trace(go.Scatter(
            x=dates, y=close_prices,
            mode='lines+markers',
            name='Close',
            line=dict(color='black', width=2),
            marker=dict(size=6),
            text=[f'${p:.2f}' for p in close_prices],
            textposition='top center'
        ))
        
        fig.update_layout(
            title=f'{ticker} ${strike} Strike {option_type.capitalize()} - 14 Day Price History<br>Expiration: {expiration}',
            xaxis_title='Date',
            yaxis_title='Option Price ($)',
            height=500,
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    def create_strategy_pnl_chart(self, strategy_results, strategy_name, current_price):
        """Create P/L chart for options strategy"""
        if not strategy_results or 'price_range' not in strategy_results:
            return go.Figure().add_annotation(text="No strategy data available",
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = go.Figure()
        
        # Add P/L line
        fig.add_trace(
            go.Scatter(
                x=strategy_results['price_range'],
                y=strategy_results['pnl'],
                mode='lines',
                name=strategy_name,
                line=dict(color=self.colors['primary'], width=3),
                fill='tozeroy',
                fillcolor='rgba(31, 119, 180, 0.2)'
            )
        )
        
        # Add zero line
        fig.add_hline(y=0, line_dash="dash", line_color="gray", 
                     annotation_text="Break-even")
        
        # Add current price line
        fig.add_vline(x=current_price, line_dash="dot", line_color="blue",
                     annotation_text=f"Current: ${current_price:.2f}")
        
        # Add breakeven points if they exist
        if strategy_results['breakeven']:
            breakevens = strategy_results['breakeven']
            if not isinstance(breakevens, list):
                breakevens = [breakevens]
            for be in breakevens:
                if be is not None:
                    fig.add_vline(x=be, line_dash="dot", line_color="green",
                                 annotation_text=f"BE: ${be:.2f}")
        
        # Add profit/loss zones
        max_profit = strategy_results['max_profit']
        max_loss = strategy_results['max_loss']
        
        profit_text = f"${max_profit:.2f}" if max_profit != float('inf') else "Unlimited"
        loss_text = f"${max_loss:.2f}" if max_loss != float('-inf') else "Unlimited"
        
        fig.update_layout(
            title=f'{strategy_name} - Profit/Loss at Expiration',
            xaxis_title='Stock Price at Expiration ($)',
            yaxis_title='Profit/Loss ($)',
            height=500,
            showlegend=True,
            hovermode='x unified',
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f'Max Profit: {profit_text}<br>Max Loss: {loss_text}<br>Cost: ${strategy_results["cost"]:.2f}',
                    showarrow=False,
                    bgcolor='rgba(255, 255, 255, 0.8)',
                    bordercolor='gray',
                    borderwidth=1,
                    font=dict(size=10)
                )
            ]
        )
        
        return fig
