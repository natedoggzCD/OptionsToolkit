import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Import custom utilities
from utils.data_fetcher import DataFetcher
from utils.options_analyzer import OptionsAnalyzer
from utils.gpt_analyzer import GPTAnalyzer
from utils.visualizations import OptionsVisualizer

def main():
    st.set_page_config(
        page_title="Stock Options Analysis Dashboard",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("📈 Stock Options Analysis Dashboard")
    st.markdown("### Comprehensive financial analysis with AI-powered insights")
    
    # Initialize session state
    if 'analyzed_ticker' not in st.session_state:
        st.session_state.analyzed_ticker = None
    if 'analysis_data' not in st.session_state:
        st.session_state.analysis_data = None
    
    # Sidebar for input
    with st.sidebar:
        st.header("Analysis Settings")
        
        # Stock ticker input
        ticker_input = st.text_input(
            "Enter Stock Ticker:",
            value="AAPL",
            help="Enter a valid stock ticker symbol (e.g., AAPL, MSFT, GOOGL)"
        ).upper().strip()
        
        # Analysis button
        analyze_button = st.button("🔍 Analyze Stock", type="primary", use_container_width=True)
        
        st.markdown("---")
        st.markdown("**Analysis includes:**")
        st.markdown("• Financial statements")
        st.markdown("• Options chain data")
        st.markdown("• Greeks calculations")
        st.markdown("• AI-powered insights")
        st.markdown("• Volatility analysis")
    
    # Main content area
    if analyze_button or st.session_state.analyzed_ticker == ticker_input:
        if analyze_button:
            st.session_state.analyzed_ticker = ticker_input
            st.session_state.analysis_data = None
        
        # Validate ticker
        data_fetcher = DataFetcher()
        if not data_fetcher.validate_ticker(ticker_input):
            st.error(f"❌ Invalid ticker symbol: {ticker_input}")
            st.stop()
        
        # Show loading spinner
        with st.spinner(f"Analyzing {ticker_input}... This may take a moment."):
            try:
                # Fetch data if not cached
                if st.session_state.analysis_data is None:
                    analysis_data = perform_analysis(ticker_input, data_fetcher)
                    st.session_state.analysis_data = analysis_data
                else:
                    analysis_data = st.session_state.analysis_data
                
                # Display results
                display_analysis_results(ticker_input, analysis_data)
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.info("Please try again with a different ticker or check your internet connection.")
    
    else:
        # Welcome screen
        st.markdown("""
        ## Welcome to the Stock Options Analysis Dashboard
        
        This comprehensive tool provides:
        
        **📊 Financial Analysis**
        - Income statement, balance sheet, and cash flow analysis
        - Key financial ratios and metrics
        
        **📈 Options Analysis**
        - Complete options chain data
        - Greeks calculations (Delta, Gamma, Theta, Vega, Rho)
        - Top nearest expiring calls and puts
        
        **🤖 AI-Powered Insights**
        - GPT-4o powered stock outlook analysis
        - Sentiment analysis based on financial performance
        - Volatility interpretation and market positioning
        
        **📉 Interactive Visualizations**
        - Historical price charts
        - Options pricing trends
        - Profit/loss diagrams
        - Volatility surfaces
        
        **Get started by entering a stock ticker in the sidebar! →**
        """)

def perform_analysis(ticker, data_fetcher):
    """Perform comprehensive stock and options analysis"""
    
    # Initialize analyzers
    options_analyzer = OptionsAnalyzer()
    gpt_analyzer = GPTAnalyzer()
    
    # Fetch basic stock info
    stock_info = data_fetcher.get_stock_info(ticker)
    
    # Fetch financial data
    financial_data = data_fetcher.get_financial_data(ticker)
    
    # Fetch options data
    options_data = data_fetcher.get_options_data(ticker)
    
    # Fetch historical price data
    hist_data = data_fetcher.get_historical_data(ticker, period="1y")
    
    # Calculate key metrics
    key_metrics = options_analyzer.calculate_key_metrics(hist_data, options_data)
    
    # Get top options
    top_options = options_analyzer.get_top_options(options_data)
    
    # Calculate Greeks for top options
    greeks_data = {}
    if top_options['calls'] or top_options['puts']:
        current_price = hist_data['Close'].iloc[-1]
        for option_type in ['calls', 'puts']:
            if top_options[option_type]:
                greeks_data[option_type] = options_analyzer.calculate_greeks(
                    top_options[option_type], current_price
                )
    
    # Generate GPT analysis
    gpt_analysis = gpt_analyzer.generate_comprehensive_analysis(
        ticker, stock_info, financial_data, options_data, key_metrics
    )
    
    return {
        'stock_info': stock_info,
        'financial_data': financial_data,
        'options_data': options_data,
        'hist_data': hist_data,
        'key_metrics': key_metrics,
        'top_options': top_options,
        'greeks_data': greeks_data,
        'gpt_analysis': gpt_analysis
    }

def display_analysis_results(ticker, analysis_data):
    """Display all analysis results in organized sections"""
    
    # AI Summary Section (Prominent at top)
    st.markdown("## 🤖 AI-Powered Analysis Summary")
    
    if analysis_data['gpt_analysis']:
        # Create columns for different analysis aspects
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Stock Outlook")
            st.markdown(analysis_data['gpt_analysis'].get('stock_outlook', 'Analysis unavailable'))
            
            st.markdown("### 💰 Financial Health")
            st.markdown(analysis_data['gpt_analysis'].get('financial_health', 'Analysis unavailable'))
        
        with col2:
            st.markdown("### 📈 Market Sentiment")
            st.markdown(analysis_data['gpt_analysis'].get('sentiment_analysis', 'Analysis unavailable'))
            
            st.markdown("### 🎯 Market Position")
            st.markdown(analysis_data['gpt_analysis'].get('market_positioning', 'Analysis unavailable'))
    
    st.markdown("---")
    
    # Stock Information
    st.markdown("## 📊 Stock Information")
    
    if analysis_data['stock_info']:
        info = analysis_data['stock_info']
        
        # Key metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Price", f"${info.get('currentPrice', 'N/A')}")
            st.metric("Market Cap", f"${info.get('marketCap', 0):,.0f}" if info.get('marketCap') else "N/A")
        
        with col2:
            st.metric("P/E Ratio", f"{info.get('forwardPE', 'N/A')}")
            st.metric("52W High", f"${info.get('fiftyTwoWeekHigh', 'N/A')}")
        
        with col3:
            st.metric("Volume", f"{info.get('volume', 0):,}")
            st.metric("52W Low", f"${info.get('fiftyTwoWeekLow', 'N/A')}")
        
        with col4:
            st.metric("Dividend Yield", f"{info.get('dividendYield', 0)*100:.2f}%" if info.get('dividendYield') else "N/A")
            st.metric("Beta", f"{info.get('beta', 'N/A')}")
    
    # Financial Data
    if analysis_data['financial_data']:
        st.markdown("## 📈 Financial Statements")
        
        tab1, tab2, tab3 = st.tabs(["Income Statement", "Balance Sheet", "Cash Flow"])
        
        with tab1:
            if not analysis_data['financial_data']['income_stmt'].empty:
                st.dataframe(analysis_data['financial_data']['income_stmt'], use_container_width=True)
            else:
                st.info("Income statement data not available")
        
        with tab2:
            if not analysis_data['financial_data']['balance_sheet'].empty:
                st.dataframe(analysis_data['financial_data']['balance_sheet'], use_container_width=True)
            else:
                st.info("Balance sheet data not available")
        
        with tab3:
            if not analysis_data['financial_data']['cash_flow'].empty:
                st.dataframe(analysis_data['financial_data']['cash_flow'], use_container_width=True)
            else:
                st.info("Cash flow statement data not available")
    
    # Historical Price Chart
    st.markdown("## 📊 Price History")
    visualizer = OptionsVisualizer()
    price_chart = visualizer.create_price_chart(analysis_data['hist_data'], ticker)
    st.plotly_chart(price_chart, use_container_width=True)
    
    # Options Analysis
    if analysis_data['options_data']:
        st.markdown("## 🎯 Options Analysis")
        
        # Volatility Analysis
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Volatility Metrics")
            if analysis_data['key_metrics']:
                st.metric("Historical Volatility (30d)", f"{analysis_data['key_metrics'].get('hist_volatility', 0):.2f}%")
                st.metric("Average IV (Calls)", f"{analysis_data['key_metrics'].get('avg_iv_calls', 0):.2f}%")
                st.metric("Average IV (Puts)", f"{analysis_data['key_metrics'].get('avg_iv_puts', 0):.2f}%")
        
        with col2:
            if analysis_data['gpt_analysis']:
                st.markdown("### 🤖 AI Volatility Analysis")
                st.markdown(analysis_data['gpt_analysis'].get('volatility_analysis', 'Analysis unavailable'))
        
        # Top Options
        st.markdown("### 🔥 Top Nearest Expiring Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top 3 Calls**")
            if analysis_data['top_options']['calls']:
                calls_df = pd.DataFrame(analysis_data['top_options']['calls'])
                st.dataframe(calls_df, use_container_width=True)
            else:
                st.info("No call options data available")
        
        with col2:
            st.markdown("**Top 3 Puts**")
            if analysis_data['top_options']['puts']:
                puts_df = pd.DataFrame(analysis_data['top_options']['puts'])
                st.dataframe(puts_df, use_container_width=True)
            else:
                st.info("No put options data available")
        
        # Greeks Analysis
        if analysis_data['greeks_data']:
            st.markdown("### 📐 Greeks Analysis")
            
            for option_type in ['calls', 'puts']:
                if option_type in analysis_data['greeks_data']:
                    st.markdown(f"**{option_type.title()} Greeks**")
                    greeks_df = pd.DataFrame(analysis_data['greeks_data'][option_type])
                    st.dataframe(greeks_df, use_container_width=True)
                    
                    # GPT Greeks explanation
                    if analysis_data['gpt_analysis']:
                        greeks_explanation = analysis_data['gpt_analysis'].get(f'greeks_explanation_{option_type}', '')
                        if greeks_explanation:
                            st.markdown(f"**AI Explanation ({option_type.title()}):**")
                            st.markdown(greeks_explanation)
        
        # Options Chain Visualization
        if analysis_data['options_data']:
            st.markdown("### 📊 Options Chain Visualization")
            options_chart = visualizer.create_options_chain_chart(analysis_data['options_data'])
            if options_chart:
                st.plotly_chart(options_chart, use_container_width=True)
        
        # Profit/Loss Diagram
        st.markdown("### 💹 Profit/Loss Analysis")
        if analysis_data['top_options']['calls'] or analysis_data['top_options']['puts']:
            current_price = analysis_data['hist_data']['Close'].iloc[-1]
            pnl_chart = visualizer.create_pnl_diagram(
                analysis_data['top_options'], current_price
            )
            if pnl_chart:
                st.plotly_chart(pnl_chart, use_container_width=True)

if __name__ == "__main__":
    main()
