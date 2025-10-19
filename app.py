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
from utils.strategy_builder import StrategyBuilder
from utils.database import Database
from utils.pdf_export import PDFExporter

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
    if 'page' not in st.session_state:
        st.session_state.page = 'Analysis'
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        
        page = st.radio(
            "Select Page:",
            ["Analysis", "Portfolio", "Alerts", "Compare"],
            key="page_selector"
        )
        st.session_state.page = page
        
        st.markdown("---")
        
        if page == "Analysis":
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
        else:
            ticker_input = None
            analyze_button = False
    
    # Main content area - Route based on selected page
    if st.session_state.page == "Analysis":
        display_analysis_page(ticker_input, analyze_button)
    elif st.session_state.page == "Portfolio":
        display_portfolio_page()
    elif st.session_state.page == "Alerts":
        display_alerts_page()
    elif st.session_state.page == "Compare":
        display_compare_page()

def display_analysis_page(ticker_input, analyze_button):
    """Display the analysis page"""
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
    
    # Export button at the top
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("📄 Export PDF Report"):
            export_pdf_report(ticker, analysis_data)
    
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
        
        tab1, tab2, tab3, tab4 = st.tabs(["Income Statement", "Balance Sheet", "Cash Flow", "Trends"])
        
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
        
        with tab4:
            display_financial_trends(analysis_data['financial_data'], ticker)
    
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
        
        # Options Strategy Builder
        st.markdown("---")
        st.markdown("## 🎯 Options Strategy Builder")
        st.markdown("Build and analyze custom options strategies")
        
        display_strategy_builder(ticker, analysis_data)

def display_strategy_builder(ticker, analysis_data):
    """Display options strategy builder interface"""
    strategy_builder = StrategyBuilder()
    visualizer = OptionsVisualizer()
    
    strategies = strategy_builder.get_strategy_types()
    
    st.markdown("### Select Strategy Type")
    strategy_key = st.selectbox(
        "Choose a strategy:",
        options=list(strategies.keys()),
        format_func=lambda x: strategies[x],
        key="strategy_selector"
    )
    
    strategy_name = strategies[strategy_key]
    current_price = analysis_data['hist_data']['Close'].iloc[-1]
    
    # Get available options
    calls_data = analysis_data['options_data']['calls']
    puts_data = analysis_data['options_data']['puts']
    
    if calls_data.empty and puts_data.empty:
        st.warning("No options data available for strategy building")
        return
    
    # Strategy-specific inputs
    st.markdown(f"### Configure {strategy_name}")
    
    strategy_result = None
    
    if strategy_key == 'bull_call_spread':
        col1, col2 = st.columns(2)
        with col1:
            lower_strike = st.number_input("Lower Strike (Buy)", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            lower_premium = st.number_input("Lower Premium (Buy)", min_value=0.0, value=5.0, step=0.1)
        with col2:
            upper_strike = st.number_input("Upper Strike (Sell)", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            upper_premium = st.number_input("Upper Premium (Sell)", min_value=0.0, value=3.0, step=0.1)
        
        if st.button("Calculate Bull Call Spread"):
            strategy_result = strategy_builder.calculate_bull_call_spread(
                lower_strike, upper_strike, lower_premium, upper_premium, current_price
            )
    
    elif strategy_key == 'bear_put_spread':
        col1, col2 = st.columns(2)
        with col1:
            lower_strike = st.number_input("Lower Strike (Sell)", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            lower_premium = st.number_input("Lower Premium (Sell)", min_value=0.0, value=3.0, step=0.1)
        with col2:
            upper_strike = st.number_input("Upper Strike (Buy)", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            upper_premium = st.number_input("Upper Premium (Buy)", min_value=0.0, value=5.0, step=0.1)
        
        if st.button("Calculate Bear Put Spread"):
            strategy_result = strategy_builder.calculate_bear_put_spread(
                lower_strike, upper_strike, lower_premium, upper_premium, current_price
            )
    
    elif strategy_key == 'long_straddle':
        col1, col2 = st.columns(2)
        with col1:
            strike = st.number_input("Strike Price", min_value=0.0, value=float(current_price), step=1.0)
            call_premium = st.number_input("Call Premium", min_value=0.0, value=5.0, step=0.1)
        with col2:
            put_premium = st.number_input("Put Premium", min_value=0.0, value=5.0, step=0.1)
        
        if st.button("Calculate Long Straddle"):
            strategy_result = strategy_builder.calculate_long_straddle(
                strike, call_premium, put_premium, current_price
            )
    
    elif strategy_key == 'short_straddle':
        col1, col2 = st.columns(2)
        with col1:
            strike = st.number_input("Strike Price", min_value=0.0, value=float(current_price), step=1.0)
            call_premium = st.number_input("Call Premium", min_value=0.0, value=5.0, step=0.1)
        with col2:
            put_premium = st.number_input("Put Premium", min_value=0.0, value=5.0, step=0.1)
        
        if st.button("Calculate Short Straddle"):
            strategy_result = strategy_builder.calculate_short_straddle(
                strike, call_premium, put_premium, current_price
            )
    
    elif strategy_key == 'long_strangle':
        col1, col2 = st.columns(2)
        with col1:
            put_strike = st.number_input("Put Strike (OTM)", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            put_premium = st.number_input("Put Premium", min_value=0.0, value=3.0, step=0.1)
        with col2:
            call_strike = st.number_input("Call Strike (OTM)", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            call_premium = st.number_input("Call Premium", min_value=0.0, value=3.0, step=0.1)
        
        if st.button("Calculate Long Strangle"):
            strategy_result = strategy_builder.calculate_long_strangle(
                call_strike, put_strike, call_premium, put_premium, current_price
            )
    
    elif strategy_key == 'short_strangle':
        col1, col2 = st.columns(2)
        with col1:
            put_strike = st.number_input("Put Strike (OTM)", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            put_premium = st.number_input("Put Premium", min_value=0.0, value=3.0, step=0.1)
        with col2:
            call_strike = st.number_input("Call Strike (OTM)", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            call_premium = st.number_input("Call Premium", min_value=0.0, value=3.0, step=0.1)
        
        if st.button("Calculate Short Strangle"):
            strategy_result = strategy_builder.calculate_short_strangle(
                call_strike, put_strike, call_premium, put_premium, current_price
            )
    
    elif strategy_key == 'iron_condor':
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Put Side**")
            put_long_strike = st.number_input("Long Put Strike", min_value=0.0, value=float(current_price * 0.90), step=1.0)
            put_long_premium = st.number_input("Long Put Premium", min_value=0.0, value=1.0, step=0.1)
            put_short_strike = st.number_input("Short Put Strike", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            put_short_premium = st.number_input("Short Put Premium", min_value=0.0, value=2.0, step=0.1)
        
        with col2:
            st.markdown("**Call Side**")
            call_short_strike = st.number_input("Short Call Strike", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            call_short_premium = st.number_input("Short Call Premium", min_value=0.0, value=2.0, step=0.1)
            call_long_strike = st.number_input("Long Call Strike", min_value=0.0, value=float(current_price * 1.10), step=1.0)
            call_long_premium = st.number_input("Long Call Premium", min_value=0.0, value=1.0, step=0.1)
        
        if st.button("Calculate Iron Condor"):
            strategy_result = strategy_builder.calculate_iron_condor(
                put_long_strike, put_short_strike, call_short_strike, call_long_strike,
                put_long_premium, put_short_premium, call_short_premium, call_long_premium,
                current_price
            )
    
    elif strategy_key == 'butterfly_spread':
        col1, col2 = st.columns(2)
        with col1:
            lower_strike = st.number_input("Lower Strike", min_value=0.0, value=float(current_price * 0.95), step=1.0)
            lower_premium = st.number_input("Lower Premium", min_value=0.0, value=3.0, step=0.1)
            middle_strike = st.number_input("Middle Strike", min_value=0.0, value=float(current_price), step=1.0)
            middle_premium = st.number_input("Middle Premium", min_value=0.0, value=5.0, step=0.1)
        with col2:
            upper_strike = st.number_input("Upper Strike", min_value=0.0, value=float(current_price * 1.05), step=1.0)
            upper_premium = st.number_input("Upper Premium", min_value=0.0, value=3.0, step=0.1)
            option_type = st.radio("Option Type", ['call', 'put'])
        
        if st.button("Calculate Butterfly Spread"):
            strategy_result = strategy_builder.calculate_butterfly_spread(
                lower_strike, middle_strike, upper_strike,
                lower_premium, middle_premium, upper_premium,
                current_price, option_type
            )
    
    # Display results
    if strategy_result:
        st.markdown("### Strategy Analysis Results")
        
        # Show metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            max_profit = strategy_result['max_profit']
            profit_text = f"${max_profit:.2f}" if max_profit != float('inf') else "Unlimited"
            st.metric("Max Profit", profit_text)
        with col2:
            max_loss = strategy_result['max_loss']
            loss_text = f"${abs(max_loss):.2f}" if max_loss != float('-inf') else "Unlimited"
            st.metric("Max Loss", loss_text)
        with col3:
            st.metric("Net Cost/Credit", f"${strategy_result['cost']:.2f}")
        
        # Show P/L chart
        pnl_chart = visualizer.create_strategy_pnl_chart(
            strategy_result, strategy_name, current_price
        )
        st.plotly_chart(pnl_chart, use_container_width=True)
        
        # Show breakeven points
        if strategy_result['breakeven']:
            breakevens = strategy_result['breakeven']
            if not isinstance(breakevens, list):
                breakevens = [breakevens]
            st.markdown("**Breakeven Points:**")
            for i, be in enumerate(breakevens, 1):
                if be is not None:
                    st.write(f"Breakeven {i}: ${be:.2f}")

def display_portfolio_page():
    """Display the portfolio tracking page"""
    st.markdown("## 💼 Portfolio Management")
    st.markdown("Track and monitor your options positions")
    
    db = Database()
    data_fetcher = DataFetcher()
    
    # Portfolio selection/creation
    tab1, tab2 = st.tabs(["View Portfolios", "Create New Portfolio"])
    
    with tab1:
        portfolios = db.get_portfolios()
        
        if not portfolios:
            st.info("No portfolios found. Create one to get started!")
        else:
            # Portfolio selector
            portfolio_names = {p['id']: p['name'] for p in portfolios}
            selected_portfolio_id = st.selectbox(
                "Select Portfolio:",
                options=list(portfolio_names.keys()),
                format_func=lambda x: portfolio_names[x]
            )
            
            if selected_portfolio_id:
                portfolio = db.get_portfolio(selected_portfolio_id)
                
                st.markdown(f"### {portfolio['name']}")
                if portfolio['description']:
                    st.write(portfolio['description'])
                
                # Portfolio actions
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    if st.button("➕ Add Position"):
                        st.session_state.show_add_position = True
                with col2:
                    if st.button("✏️ Edit Portfolio"):
                        st.session_state.show_edit_portfolio = selected_portfolio_id
                with col3:
                    if st.button("🗑️ Delete Portfolio"):
                        db.delete_portfolio(selected_portfolio_id)
                        st.success("Portfolio deleted!")
                        st.rerun()
                
                # Add position form
                if st.session_state.get('show_add_position', False):
                    st.markdown("#### Add New Position")
                    with st.form("add_position_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            ticker = st.text_input("Ticker Symbol").upper()
                            option_type = st.selectbox("Position Type", ['call', 'put', 'stock'])
                            strike_price = st.number_input("Strike Price", min_value=0.0, step=1.0)
                            expiration_date = st.date_input("Expiration Date")
                        with col2:
                            strategy_type = st.selectbox("Strategy", 
                                ['Single Option', 'Bull Call Spread', 'Bear Put Spread', 
                                 'Long Straddle', 'Long Strangle', 'Iron Condor'])
                            quantity = st.number_input("Quantity", min_value=1, value=1)
                            entry_price = st.number_input("Entry Price", min_value=0.0, step=0.01)
                            notes = st.text_area("Notes (optional)")
                        
                        submitted = st.form_submit_button("Add Position")
                        if submitted:
                            if ticker:
                                db.add_position(
                                    selected_portfolio_id, ticker, option_type, strategy_type,
                                    strike_price, expiration_date, quantity, entry_price, notes
                                )
                                st.success(f"Added {ticker} position!")
                                st.session_state.show_add_position = False
                                st.rerun()
                            else:
                                st.error("Please enter a ticker symbol")
                
                # Display positions
                st.markdown("#### Positions")
                positions = db.get_portfolio_positions(selected_portfolio_id)
                
                if not positions:
                    st.info("No positions in this portfolio. Add one to get started!")
                else:
                    # Calculate total P&L
                    total_value = 0
                    total_cost = 0
                    
                    for pos in positions:
                        ticker = pos['ticker']
                        
                        # Fetch current price
                        try:
                            stock = yf.Ticker(ticker)
                            current_price = stock.history(period='1d')['Close'].iloc[-1]
                            db.update_position_price(pos['id'], current_price)
                            pos['current_price'] = current_price
                        except:
                            current_price = pos['current_price'] if pos['current_price'] else pos['entry_price']
                        
                        position_value = current_price * pos['quantity']
                        position_cost = pos['entry_price'] * pos['quantity']
                        total_value += position_value
                        total_cost += position_cost
                    
                    total_pnl = total_value - total_cost
                    pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0
                    
                    # Show summary metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Value", f"${total_value:,.2f}")
                    with col2:
                        st.metric("Total Cost", f"${total_cost:,.2f}")
                    with col3:
                        st.metric("Total P&L", f"${total_pnl:,.2f}", 
                                 delta=f"{pnl_pct:.2f}%")
                    with col4:
                        st.metric("Positions", len(positions))
                    
                    # Display positions table
                    positions_df = pd.DataFrame([{
                        'Ticker': p['ticker'],
                        'Type': p['option_type'],
                        'Strategy': p['strategy_type'],
                        'Strike': p['strike_price'],
                        'Expiration': p['expiration_date'],
                        'Quantity': p['quantity'],
                        'Entry Price': f"${p['entry_price']:.2f}",
                        'Current Price': f"${p['current_price']:.2f}" if p['current_price'] else 'N/A',
                        'P&L': f"${(p['current_price'] - p['entry_price']) * p['quantity']:.2f}" if p['current_price'] else 'N/A'
                    } for p in positions])
                    
                    st.dataframe(positions_df, use_container_width=True)
                    
                    # Position actions
                    st.markdown("#### Manage Positions")
                    position_to_delete = st.selectbox(
                        "Select position to delete:",
                        options=[p['id'] for p in positions],
                        format_func=lambda x: f"{next(p['ticker'] for p in positions if p['id'] == x)} - {next(p['option_type'] for p in positions if p['id'] == x)}"
                    )
                    
                    if st.button("Delete Selected Position"):
                        db.delete_position(position_to_delete)
                        st.success("Position deleted!")
                        st.rerun()
    
    with tab2:
        st.markdown("### Create New Portfolio")
        with st.form("create_portfolio_form"):
            portfolio_name = st.text_input("Portfolio Name")
            portfolio_desc = st.text_area("Description (optional)")
            
            submitted = st.form_submit_button("Create Portfolio")
            if submitted:
                if portfolio_name:
                    db.create_portfolio(portfolio_name, portfolio_desc)
                    st.success(f"Portfolio '{portfolio_name}' created!")
                    st.rerun()
                else:
                    st.error("Please enter a portfolio name")

def display_alerts_page():
    """Display the alerts management page"""
    st.markdown("## 🔔 Alerts Management")
    st.markdown("Set up alerts for Greeks changes and volatility spikes")
    
    db = Database()
    
    tab1, tab2, tab3 = st.tabs(["Active Alerts", "Create Alert", "Alert History"])
    
    with tab1:
        st.markdown("### Active Alerts")
        alerts = db.get_active_alerts()
        
        if not alerts:
            st.info("No active alerts. Create one to get started!")
        else:
            for alert in alerts:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"**{alert['ticker']}** - {alert['metric_name']} {alert['comparison_operator']} {alert['threshold_value']}")
                with col2:
                    if st.button("Deactivate", key=f"deactivate_{alert['id']}"):
                        db.deactivate_alert(alert['id'])
                        st.success("Alert deactivated!")
                        st.rerun()
                with col3:
                    if st.button("Delete", key=f"delete_{alert['id']}"):
                        db.delete_alert(alert['id'])
                        st.success("Alert deleted!")
                        st.rerun()
    
    with tab2:
        st.markdown("### Create New Alert")
        with st.form("create_alert_form"):
            col1, col2 = st.columns(2)
            with col1:
                ticker = st.text_input("Ticker Symbol").upper()
                alert_type = st.selectbox("Alert Type", ['Greeks', 'Volatility', 'Price'])
                metric_name = st.selectbox("Metric", 
                    ['Delta', 'Gamma', 'Theta', 'Vega', 'Implied Volatility', 'Historical Volatility', 'Price'])
            with col2:
                comparison_operator = st.selectbox("Condition", ['>', '<', '>=', '<=', '='])
                threshold_value = st.number_input("Threshold Value", min_value=0.0, step=0.01)
            
            submitted = st.form_submit_button("Create Alert")
            if submitted:
                if ticker:
                    db.create_alert(ticker, alert_type, metric_name, threshold_value, comparison_operator)
                    st.success(f"Alert created for {ticker}!")
                    st.rerun()
                else:
                    st.error("Please enter a ticker symbol")
    
    with tab3:
        st.markdown("### Recent Triggered Alerts")
        recent_alerts = db.get_recent_alerts(limit=20)
        
        if not recent_alerts:
            st.info("No triggered alerts yet")
        else:
            alerts_df = pd.DataFrame([{
                'Time': a['triggered_at'],
                'Ticker': a['ticker'],
                'Metric': a['metric_name'],
                'Value': a['metric_value'],
                'Threshold': a['threshold_value'],
                'Message': a['message']
            } for a in recent_alerts])
            
            st.dataframe(alerts_df, use_container_width=True)

def display_compare_page():
    """Display the comparison page for multiple tickers"""
    st.markdown("## 📊 Stock Comparison")
    st.markdown("Compare multiple stocks side-by-side")
    
    # Input for tickers to compare
    col1, col2, col3 = st.columns(3)
    with col1:
        ticker1 = st.text_input("Ticker 1", value="AAPL").upper().strip()
    with col2:
        ticker2 = st.text_input("Ticker 2", value="MSFT").upper().strip()
    with col3:
        ticker3 = st.text_input("Ticker 3 (optional)", value="").upper().strip()
    
    tickers = [t for t in [ticker1, ticker2, ticker3] if t]
    
    if st.button("Compare Stocks", type="primary"):
        if len(tickers) < 2:
            st.error("Please enter at least 2 tickers to compare")
            st.stop()
        
        data_fetcher = DataFetcher()
        visualizer = OptionsVisualizer()
        
        # Validate tickers
        invalid_tickers = []
        for ticker in tickers:
            if not data_fetcher.validate_ticker(ticker):
                invalid_tickers.append(ticker)
        
        if invalid_tickers:
            st.error(f"Invalid tickers: {', '.join(invalid_tickers)}")
            st.stop()
        
        with st.spinner("Fetching data for comparison..."):
            # Fetch data for all tickers
            comparison_data = {}
            for ticker in tickers:
                try:
                    stock_info = data_fetcher.get_stock_info(ticker)
                    hist_data = data_fetcher.get_historical_data(ticker, period="1y")
                    options_data = data_fetcher.get_options_data(ticker)
                    
                    comparison_data[ticker] = {
                        'stock_info': stock_info,
                        'hist_data': hist_data,
                        'options_data': options_data
                    }
                except Exception as e:
                    st.error(f"Error fetching data for {ticker}: {str(e)}")
                    continue
        
        if len(comparison_data) < 2:
            st.error("Could not fetch data for enough tickers to compare")
            st.stop()
        
        # Display comparison
        st.markdown("### Key Metrics Comparison")
        
        # Build comparison table
        metrics_data = []
        for ticker, data in comparison_data.items():
            info = data['stock_info']
            metrics_data.append({
                'Ticker': ticker,
                'Price': f"${info.get('currentPrice', 'N/A')}",
                'Market Cap': f"${info.get('marketCap', 0):,.0f}" if info.get('marketCap') else 'N/A',
                'P/E Ratio': f"{info.get('forwardPE', 'N/A')}",
                '52W High': f"${info.get('fiftyTwoWeekHigh', 'N/A')}",
                '52W Low': f"${info.get('fiftyTwoWeekLow', 'N/A')}",
                'Beta': f"{info.get('beta', 'N/A')}",
                'Volume': f"{info.get('volume', 0):,}"
            })
        
        metrics_df = pd.DataFrame(metrics_data)
        st.dataframe(metrics_df, use_container_width=True)
        
        # Price comparison chart
        st.markdown("### Price Comparison (Normalized to 100)")
        
        price_fig = go.Figure()
        for ticker, data in comparison_data.items():
            hist = data['hist_data']
            if not hist.empty:
                # Normalize to 100 for comparison
                normalized = (hist['Close'] / hist['Close'].iloc[0]) * 100
                price_fig.add_trace(
                    go.Scatter(
                        x=hist.index,
                        y=normalized,
                        mode='lines',
                        name=ticker,
                        line=dict(width=2)
                    )
                )
        
        price_fig.update_layout(
            title='Normalized Price Performance',
            xaxis_title='Date',
            yaxis_title='Normalized Price (Starting at 100)',
            height=500,
            hovermode='x unified',
            showlegend=True
        )
        
        st.plotly_chart(price_fig, use_container_width=True)
        
        # Volatility comparison
        st.markdown("### Volatility Comparison")
        
        volatility_data = []
        for ticker, data in comparison_data.items():
            hist = data['hist_data']
            if not hist.empty:
                returns = hist['Close'].pct_change().dropna()
                hist_vol = returns.rolling(30).std().iloc[-1] * np.sqrt(252) * 100
                
                volatility_data.append({
                    'Ticker': ticker,
                    'Historical Volatility (30d)': f"{hist_vol:.2f}%"
                })
        
        vol_df = pd.DataFrame(volatility_data)
        st.dataframe(vol_df, use_container_width=True)
        
        # Options comparison
        st.markdown("### Options Activity Comparison")
        
        options_comparison = []
        for ticker, data in comparison_data.items():
            calls = data['options_data']['calls']
            puts = data['options_data']['puts']
            
            avg_iv_calls = calls['impliedVolatility'].mean() * 100 if not calls.empty and 'impliedVolatility' in calls.columns else 0
            avg_iv_puts = puts['impliedVolatility'].mean() * 100 if not puts.empty and 'impliedVolatility' in puts.columns else 0
            
            options_comparison.append({
                'Ticker': ticker,
                'Calls Available': len(calls),
                'Puts Available': len(puts),
                'Avg IV (Calls)': f"{avg_iv_calls:.2f}%",
                'Avg IV (Puts)': f"{avg_iv_puts:.2f}%"
            })
        
        options_df = pd.DataFrame(options_comparison)
        st.dataframe(options_df, use_container_width=True)
        
        # Volume comparison chart
        st.markdown("### Trading Volume Comparison")
        
        volume_fig = make_subplots(
            rows=len(comparison_data), cols=1,
            shared_xaxes=True,
            subplot_titles=[f"{ticker} Volume" for ticker in comparison_data.keys()],
            vertical_spacing=0.05
        )
        
        for idx, (ticker, data) in enumerate(comparison_data.items(), 1):
            hist = data['hist_data']
            if not hist.empty:
                volume_fig.add_trace(
                    go.Bar(
                        x=hist.index,
                        y=hist['Volume'],
                        name=ticker,
                        showlegend=False
                    ),
                    row=idx, col=1
                )
        
        volume_fig.update_layout(
            height=300 * len(comparison_data),
            showlegend=False
        )
        
        st.plotly_chart(volume_fig, use_container_width=True)

def display_financial_trends(financial_data, ticker):
    """Display historical financial trends and multi-quarter comparisons"""
    st.markdown("### Multi-Quarter Financial Trends")
    
    if financial_data['income_stmt'].empty:
        st.info("No financial trend data available")
        return
    
    # Revenue trend
    income_stmt = financial_data['income_stmt']
    
    if 'Total Revenue' in income_stmt.columns:
        st.markdown("#### Revenue Trend")
        
        revenue_fig = go.Figure()
        revenue_fig.add_trace(
            go.Bar(
                x=[str(idx)[:10] for idx in income_stmt.index],
                y=income_stmt['Total Revenue'],
                name='Revenue',
                marker_color='lightblue'
            )
        )
        
        revenue_fig.update_layout(
            title=f'{ticker} Revenue Over Time',
            xaxis_title='Quarter/Year',
            yaxis_title='Revenue ($)',
            height=400
        )
        
        st.plotly_chart(revenue_fig, use_container_width=True)
    
    # Net Income trend
    if 'Net Income' in income_stmt.columns:
        st.markdown("#### Net Income Trend")
        
        net_income_fig = go.Figure()
        net_income_fig.add_trace(
            go.Scatter(
                x=[str(idx)[:10] for idx in income_stmt.index],
                y=income_stmt['Net Income'],
                mode='lines+markers',
                name='Net Income',
                line=dict(color='green', width=2),
                marker=dict(size=8)
            )
        )
        
        net_income_fig.update_layout(
            title=f'{ticker} Net Income Over Time',
            xaxis_title='Quarter/Year',
            yaxis_title='Net Income ($)',
            height=400
        )
        
        st.plotly_chart(net_income_fig, use_container_width=True)
    
    # Calculate growth rates
    st.markdown("#### Quarter-over-Quarter Growth Rates")
    
    growth_data = []
    if 'Total Revenue' in income_stmt.columns:
        revenue_growth = income_stmt['Total Revenue'].pct_change() * 100
        for idx, val in revenue_growth.items():
            if not pd.isna(val):
                growth_data.append({
                    'Period': str(idx)[:10],
                    'Revenue Growth': f"{val:.2f}%"
                })
    
    if growth_data:
        growth_df = pd.DataFrame(growth_data)
        st.dataframe(growth_df, use_container_width=True)
    
    # Margin analysis
    if 'Total Revenue' in income_stmt.columns and 'Net Income' in income_stmt.columns:
        st.markdown("#### Profit Margin Trend")
        
        profit_margin = (income_stmt['Net Income'] / income_stmt['Total Revenue']) * 100
        
        margin_fig = go.Figure()
        margin_fig.add_trace(
            go.Scatter(
                x=[str(idx)[:10] for idx in income_stmt.index],
                y=profit_margin,
                mode='lines+markers',
                name='Profit Margin %',
                line=dict(color='purple', width=2),
                marker=dict(size=8),
                fill='tozeroy'
            )
        )
        
        margin_fig.update_layout(
            title=f'{ticker} Profit Margin Trend',
            xaxis_title='Quarter/Year',
            yaxis_title='Profit Margin (%)',
            height=400
        )
        
        st.plotly_chart(margin_fig, use_container_width=True)

def export_pdf_report(ticker, analysis_data):
    """Export analysis report to PDF"""
    try:
        exporter = PDFExporter()
        
        # Create PDF
        import tempfile
        temp_dir = tempfile.gettempdir()
        pdf_path = f"{temp_dir}/{ticker}_analysis_report.pdf"
        
        exporter.export_analysis_report(
            ticker,
            analysis_data.get('stock_info', {}),
            analysis_data.get('financial_data', {}),
            analysis_data,
            analysis_data.get('gpt_analysis', {}),
            output_path=pdf_path
        )
        
        # Read the PDF file
        with open(pdf_path, 'rb') as f:
            pdf_data = f.read()
        
        # Provide download button
        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_data,
            file_name=f"{ticker}_analysis_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf"
        )
        
        st.success("PDF report generated successfully!")
        
    except Exception as e:
        st.error(f"Error generating PDF: {str(e)}")

if __name__ == "__main__":
    main()
