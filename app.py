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
            ["Analysis", "Watchlist", "Compare"],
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
    elif st.session_state.page == "Watchlist":
        display_watchlist_page()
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
        
        **🤖 AI-Powered Insights (GPT-4o)**
        - Stock outlook and market sentiment analysis
        - **Simple option trade recommendations for beginners**
        - Clear explanations of when trades make money and what the risks are
        
        **📋 Watchlist & Saved Reports**
        - Automatically saves your searches so you don't have to re-run analysis
        - Quick access to cached reports
        
        **📉 Interactive Visualizations**
        - Historical price charts
        - Options pricing trends
        - Profit/loss diagrams for different strategies
        
        **💡 Beginner-Friendly**
        - Simple explanations for those new to options trading
        - Focus on basic calls and puts (not advanced strategies)
        
        **Get started by entering a stock ticker in the sidebar! →**
        """)

def perform_analysis(ticker, data_fetcher):
    """Perform comprehensive stock and options analysis"""
    
    # Capture analysis start time with timezone info
    from datetime import timezone
    analysis_timestamp_utc = datetime.now(timezone.utc)
    analysis_timestamp_display = analysis_timestamp_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
    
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
    
    # Save to database (convert DataFrames to serializable format)
    try:
        db = Database()
        
        # Helper function to convert DataFrame to JSON-serializable dict
        def df_to_serializable(df):
            if df.empty:
                return {}
            # Reset index to convert any datetime indices to columns
            df_reset = df.reset_index()
            # Convert to dict and handle any datetime/Timestamp objects
            return df_reset.astype(str).to_dict()
        
        analysis_result = {
            'stock_info': stock_info,
            'financial_data': {
                'income_stmt': df_to_serializable(financial_data['income_stmt']),
                'balance_sheet': df_to_serializable(financial_data['balance_sheet']),
                'cash_flow': df_to_serializable(financial_data['cash_flow'])
            },
            'key_metrics': key_metrics,
            'gpt_analysis': gpt_analysis,
            'analyzed_at': analysis_timestamp_utc.isoformat()
        }
        db.save_report(ticker, analysis_result)
        db.add_to_watchlist(ticker, notes=f"Last analyzed: {analysis_timestamp_display}")
    except Exception as db_error:
        # Log the database error but don't fail the analysis
        st.warning(f"⚠️ Analysis completed but couldn't save to database: {str(db_error)}")
        st.info("Your analysis results are still available below, but won't be cached for later viewing.")
    
    return {
        'stock_info': stock_info,
        'financial_data': financial_data,
        'options_data': options_data,
        'hist_data': hist_data,
        'key_metrics': key_metrics,
        'top_options': top_options,
        'greeks_data': greeks_data,
        'gpt_analysis': gpt_analysis,
        'analyzed_at': analysis_timestamp_utc.isoformat(),
        'analyzed_at_display': analysis_timestamp_display
    }

def strip_latex_delimiters(text):
    """Remove LaTeX/math delimiters that cause Streamlit rendering issues"""
    if not isinstance(text, str):
        return text
    # Remove common LaTeX delimiters
    text = text.replace('$', '')
    text = text.replace('\\(', '').replace('\\)', '')
    text = text.replace('\\[', '').replace('\\]', '')
    return text

def display_analysis_results(ticker, analysis_data):
    """Display all analysis results in organized sections"""
    
    # Export button at the top
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("📄 Export PDF Report"):
            export_pdf_report(ticker, analysis_data)
    
    # Professional Equity Research Report Header
    st.markdown(f"## 📊 {ticker} – Equity Research Summary")
    
    # Data Sources & Timestamps Section
    with st.expander("📅 Data Sources & Timestamps", expanded=False):
        st.markdown("### Data Provenance")
        
        # Analysis metadata - use actual generation time from when data was fetched
        analysis_time = analysis_data.get('analyzed_at_display', 'Timestamp unavailable')
        st.markdown(f"**Analysis Generated:** {analysis_time}")
        
        # Show data freshness for market data
        if analysis_data.get('hist_data') is not None and not analysis_data['hist_data'].empty:
            last_quote_date = analysis_data['hist_data'].index[-1].strftime("%Y-%m-%d")
            st.markdown(f"**Last Market Data:** {last_quote_date}")
        
        # Stock data sources
        st.markdown("---")
        st.markdown("### Data Sources")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**📊 Market Data Source:**")
            st.markdown("- Provider: Yahoo Finance (yfinance API)")
            st.markdown("- Real-time stock quotes")
            st.markdown("- Historical price data (1 year)")
            st.markdown("- Options chain data (all expirations)")
            
        with col2:
            st.markdown("**📰 News & Analysis:**")
            st.markdown("- AI Model: GPT-4o Search Preview")
            st.markdown("- Web search: Real-time news & reports")
            st.markdown("- Analyst updates & earnings reports")
            st.markdown("- Industry developments")
        
        # Financial statement dates
        if analysis_data.get('financial_data'):
            st.markdown("---")
            st.markdown("### Financial Statement Dates")
            
            fin_data = analysis_data['financial_data']
            if not fin_data['income_stmt'].empty:
                latest_income = str(fin_data['income_stmt'].index[0])[:10]
                st.markdown(f"**Latest Income Statement:** {latest_income}")
            if not fin_data['balance_sheet'].empty:
                latest_bs = str(fin_data['balance_sheet'].index[0])[:10]
                st.markdown(f"**Latest Balance Sheet:** {latest_bs}")
            if not fin_data['cash_flow'].empty:
                latest_cf = str(fin_data['cash_flow'].index[0])[:10]
                st.markdown(f"**Latest Cash Flow:** {latest_cf}")
        
        # Technical metrics calculation date
        st.markdown("---")
        st.markdown("### Technical Analysis")
        st.markdown(f"**Calculated:** {analysis_time}")
        st.markdown("**Based on:** 1-year historical price data")
        st.markdown("**Indicators:** SMA-20, SMA-50, SMA-200, RSI, Put/Call Ratio")
        
        st.markdown("---")
        st.markdown("### ℹ️ Data Accuracy & Verification")
        st.info(f"""
**Market Data Accuracy:**
- All stock quotes, financial statements, and options data are pulled directly from Yahoo Finance API
- Historical price data covers 1 year through {analysis_data.get('hist_data').index[-1].strftime("%Y-%m-%d") if analysis_data.get('hist_data') is not None and not analysis_data['hist_data'].empty else 'latest available date'}
- Financial statements reflect the most recent quarterly/annual filings available in Yahoo Finance database

**AI Analysis Sources:**
- AI model performs real-time web search for recent news, earnings reports, and analyst updates
- Analysis incorporates breaking developments, management commentary, and industry trends
- While specific URLs are not displayed, the model searches multiple financial news sources and analyst reports

**How to Verify:**
1. Cross-check stock prices and financial metrics with your broker or Yahoo Finance directly
2. Review financial statement dates above to ensure recency
3. Confirm recent news mentions by searching the ticker on financial news sites
4. For critical investment decisions, verify AI insights with primary sources
        """)
    
    if analysis_data['gpt_analysis']:
        gpt = analysis_data['gpt_analysis']
        
        # Executive Summary
        st.markdown("### Executive Summary")
        # Use st.write instead of st.markdown to avoid formatting issues
        exec_summary = gpt.get('executive_summary', 'Analysis unavailable')
        # Strip any LaTeX delimiters that might cause rendering issues
        if isinstance(exec_summary, str):
            # Remove common LaTeX delimiters
            exec_summary = exec_summary.replace('$', '')
            exec_summary = exec_summary.replace('\\(', '').replace('\\)', '')
            exec_summary = exec_summary.replace('\\[', '').replace('\\]', '')
        st.text(exec_summary)  # Use st.text for plain text rendering, no markdown/LaTeX
        st.markdown("---")
        
        # Quick Facts Table
        st.markdown("### 1. Quick Facts")
        quick_facts = gpt.get('quick_facts', {})
        
        # Strip LaTeX delimiters from all values to prevent rendering issues
        quick_facts_data = {
            "Item": ["Debt-to-Equity", "Debt-to-Assets", "Net Debt", "Total Assets", "Total Equity", 
                     "Cash Position", "Technical Trend", "Options Sentiment", "Valuation"],
            "Value": [
                strip_latex_delimiters(quick_facts.get('debt_to_equity', 'N/A')),
                strip_latex_delimiters(quick_facts.get('debt_to_assets', 'N/A')),
                strip_latex_delimiters(quick_facts.get('net_debt', 'N/A')),
                strip_latex_delimiters(quick_facts.get('total_assets', 'N/A')),
                strip_latex_delimiters(quick_facts.get('total_equity', 'N/A')),
                strip_latex_delimiters(quick_facts.get('cash_position', 'N/A')),
                strip_latex_delimiters(quick_facts.get('technical_trend', 'N/A')),
                strip_latex_delimiters(quick_facts.get('options_sentiment', 'N/A')),
                strip_latex_delimiters(quick_facts.get('valuation_metrics', 'N/A'))
            ]
        }
        st.table(pd.DataFrame(quick_facts_data))
        
        # Financial Health Snapshot
        st.markdown("### 2. Financial Health Snapshot")
        fin_health = gpt.get('financial_health', {})
        
        if fin_health:
            fin_health_data = {
                "Metric": [],
                "Current": [],
                "Trend": [],
                "Interpretation": []
            }
            
            for category in ['leverage', 'liquidity', 'profitability', 'cash_flow']:
                if category in fin_health:
                    cat_data = fin_health[category]
                    fin_health_data["Metric"].append(category.replace('_', ' ').title())
                    fin_health_data["Current"].append(strip_latex_delimiters(cat_data.get('metric', 'N/A')))
                    fin_health_data["Trend"].append(strip_latex_delimiters(cat_data.get('trend', 'N/A')))
                    fin_health_data["Interpretation"].append(strip_latex_delimiters(cat_data.get('interpretation', 'N/A')))
            
            if fin_health_data["Metric"]:
                st.table(pd.DataFrame(fin_health_data))
        
        # Technical & Options Landscape
        st.markdown("### 3. Technical & Options Landscape")
        # Use st.text for plain text rendering without markdown/LaTeX
        technical_landscape = gpt.get('technical_options_landscape', 'Analysis unavailable')
        if isinstance(technical_landscape, str):
            # Remove common LaTeX delimiters
            technical_landscape = technical_landscape.replace('$', '')
            technical_landscape = technical_landscape.replace('\\(', '').replace('\\)', '')
            technical_landscape = technical_landscape.replace('\\[', '').replace('\\]', '')
        st.text(technical_landscape)
        
        # Catalysts & Potential Upside
        st.markdown("### 4. Catalysts & Potential Upside")
        catalysts = gpt.get('catalysts', [])
        
        if catalysts:
            catalysts_data = {
                "Catalyst": [],
                "Why It Matters": [],
                "Timing": []
            }
            
            for catalyst in catalysts:
                catalysts_data["Catalyst"].append(strip_latex_delimiters(catalyst.get('catalyst', 'N/A')))
                catalysts_data["Why It Matters"].append(strip_latex_delimiters(catalyst.get('why_matters', 'N/A')))
                catalysts_data["Timing"].append(strip_latex_delimiters(catalyst.get('timing', 'N/A')))
            
            st.table(pd.DataFrame(catalysts_data))
        
        # Risks & Caveats
        st.markdown("### 5. Risks & Caveats")
        risks = gpt.get('risks', [])
        
        if risks:
            risks_data = {
                "Risk": [],
                "Impact": [],
                "Mitigation": []
            }
            
            for risk in risks:
                risks_data["Risk"].append(strip_latex_delimiters(risk.get('risk', 'N/A')))
                risks_data["Impact"].append(strip_latex_delimiters(risk.get('impact', 'N/A')))
                risks_data["Mitigation"].append(strip_latex_delimiters(risk.get('mitigation', 'N/A')))
            
            st.table(pd.DataFrame(risks_data))
        
        # Recommendation
        st.markdown("### 6. Recommendation")
        recommendation = gpt.get('recommendation', {})
        
        if recommendation:
            rating = recommendation.get('rating', 'Neutral')
            
            # Color-code the recommendation
            if 'buy' in rating.lower():
                st.success(f"**Rating: {rating}**")
            elif 'hold' in rating.lower() or 'neutral' in rating.lower():
                st.info(f"**Rating: {rating}**")
            elif 'avoid' in rating.lower() or 'sell' in rating.lower():
                st.warning(f"**Rating: {rating}**")
            else:
                st.info(f"**Rating: {rating}**")
            
            st.markdown(f"**Why?** {strip_latex_delimiters(recommendation.get('rationale', 'N/A'))}")
            
            st.markdown("**What to Watch:**")
            watch_items = recommendation.get('watch_items', [])
            for item in watch_items:
                st.markdown(f"- {strip_latex_delimiters(item)}")
            
            st.markdown(f"**Potential Action:** {strip_latex_delimiters(recommendation.get('potential_action', 'N/A'))}")
        
        # Bottom Line
        st.markdown("---")
        st.markdown("### Bottom Line")
        st.info(gpt.get('bottom_line', 'Analysis summary unavailable'))
    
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
        
        # Volatility Metrics
        st.markdown("### 📊 Volatility Metrics")
        if analysis_data['key_metrics']:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Historical Volatility (30d)", f"{analysis_data['key_metrics'].get('hist_volatility', 0):.2f}%")
            with col2:
                st.metric("Average IV (Calls)", f"{analysis_data['key_metrics'].get('avg_iv_calls', 0):.2f}%")
            with col3:
                st.metric("Average IV (Puts)", f"{analysis_data['key_metrics'].get('avg_iv_puts', 0):.2f}%")
        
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
        
        # Options Chain Visualization
        if analysis_data['options_data']:
            st.markdown("### 📊 Options Chain Visualization")
            options_chart = visualizer.create_options_chain_chart(analysis_data['options_data'])
            if options_chart:
                st.plotly_chart(options_chart, use_container_width=True, key="options_chart")
            
            # Interactive option price history selector
            st.markdown("#### 📈 View 14-Day Price History for Specific Option")
            col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
            
            with col1:
                option_type_select = st.selectbox(
                    "Option Type",
                    options=['Call', 'Put'],
                    key="hist_option_type"
                )
            
            # Get available options for selected option type
            option_type_lower = option_type_select.lower()
            if option_type_lower == 'call' and not analysis_data['options_data']['calls'].empty:
                available_options = analysis_data['options_data']['calls'].copy()
            elif option_type_lower == 'put' and not analysis_data['options_data']['puts'].empty:
                available_options = analysis_data['options_data']['puts'].copy()
            else:
                available_options = pd.DataFrame()
            
            if not available_options.empty:
                # Get unique strikes sorted by volume
                strike_volumes = available_options.groupby('strike')['volume'].sum().sort_values(ascending=False)
                
                with col2:
                    strike_select = st.selectbox(
                        "Strike Price",
                        options=strike_volumes.index.tolist(),
                        format_func=lambda x: f"${x:.2f} (Vol: {strike_volumes[x]:,.0f})",
                        key="hist_strike"
                    )
                
                # Get available expirations for selected strike
                strike_options = available_options[available_options['strike'] == strike_select].copy()
                available_expirations = strike_options['expiration'].unique().tolist()
                
                with col3:
                    expiration_select = st.selectbox(
                        "Expiration Date",
                        options=available_expirations,
                        key="hist_expiration"
                    )
                
                with col4:
                    show_history = st.button("Show History", key="show_hist_btn")
                
                if show_history:
                    with st.spinner(f"Loading 14-day price history for ${strike_select} {option_type_select} expiring {expiration_select}..."):
                        data_fetcher = DataFetcher()
                        hist_data = data_fetcher.get_options_history(
                            ticker, option_type_lower, strike_select, expiration_select, period="14d"
                        )
                        
                        if not hist_data.empty:
                            st.success(f"✅ Found {len(hist_data)} trading days of data")
                            history_chart = visualizer.create_option_history_chart(
                                hist_data, ticker, strike_select, option_type_lower, expiration_select
                            )
                            st.plotly_chart(history_chart, use_container_width=True)
                        else:
                            st.warning(f"⚠️ No historical data available for ${strike_select} {option_type_select} option expiring {expiration_select}. This may be a newer contract with limited trading history.")
            else:
                st.info(f"No {option_type_select} options data available")
        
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
        st.markdown("## 🎯 Options Strategy Builder (Advanced)")
        st.info("📚 **Note:** The strategy builder below shows advanced multi-leg strategies (spreads, straddles, iron condors, etc.) that require more experience and advanced options trading permissions. These strategies are for educational purposes only.")
        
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

def load_cached_report(report_data):
    """Load a cached report and convert back to expected format"""
    # Convert financial data back to DataFrames
    financial_data = {
        'income_stmt': pd.DataFrame(report_data['financial_data'].get('income_stmt', {})),
        'balance_sheet': pd.DataFrame(report_data['financial_data'].get('balance_sheet', {})),
        'cash_flow': pd.DataFrame(report_data['financial_data'].get('cash_flow', {}))
    }
    
    # Return analysis data structure (without options_data, hist_data which need refresh)
    return {
        'stock_info': report_data.get('stock_info', {}),
        'financial_data': financial_data,
        'key_metrics': report_data.get('key_metrics', {}),
        'gpt_analysis': report_data.get('gpt_analysis', {}),
        'options_data': {'calls': pd.DataFrame(), 'puts': pd.DataFrame()},  # Empty for cached
        'hist_data': pd.DataFrame(),  # Empty for cached
        'top_options': {'calls': pd.DataFrame(), 'puts': pd.DataFrame()},  # Empty for cached
        'greeks_data': {}  # Empty for cached
    }

def display_watchlist_page():
    """Display the watchlist page with saved searches"""
    st.markdown("## 📋 Watchlist & Saved Reports")
    st.markdown("Quick access to your recent searches and cached analysis")
    
    db = Database()
    
    # Get watchlist and saved reports
    watchlist = db.get_watchlist()
    saved_reports = db.get_all_saved_reports()
    
    if not watchlist:
        st.info("No stocks in your watchlist yet. Analyze a stock to add it automatically!")
    else:
        st.markdown("### 🔖 Your Watchlist")
        
        # Display watchlist items
        for item in watchlist:
            col1, col2, col3, col4 = st.columns([2, 3, 2, 1])
            
            with col1:
                st.markdown(f"**{item['ticker']}**")
            
            with col2:
                st.text(item['notes'] if item['notes'] else "No notes")
            
            with col3:
                # Check if we have a saved report
                saved_report = db.get_saved_report(item['ticker'])
                if saved_report:
                    # Handle both datetime objects and strings
                    created_at = saved_report['created_at']
                    if isinstance(created_at, str):
                        created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00').replace('+00:00', ''))
                    
                    report_age = datetime.now() - created_at
                    if report_age.days == 0:
                        age_str = f"{report_age.seconds // 3600}h ago"
                    else:
                        age_str = f"{report_age.days}d ago"
                    
                    if st.button(f"📊 View Report ({age_str})", key=f"view_{item['ticker']}"):
                        # Load cached report
                        st.session_state.analyzed_ticker = item['ticker']
                        st.session_state.analysis_data = load_cached_report(saved_report['report_data'])
                        st.session_state.page = 'Analysis'
                        st.rerun()
                else:
                    st.text("No saved report")
            
            with col4:
                if st.button("🗑️", key=f"del_{item['ticker']}"):
                    db.remove_from_watchlist(item['ticker'])
                    st.success(f"Removed {item['ticker']}")
                    st.rerun()
        
        st.markdown("---")
        
        # Update/Refresh buttons
        st.markdown("### ⚡ Quick Actions")
        col1, col2 = st.columns(2)
        
        with col1:
            refresh_ticker = st.selectbox(
                "Select stock to refresh:",
                options=[w['ticker'] for w in watchlist]
            )
        
        with col2:
            if st.button("🔄 Refresh Analysis", type="primary"):
                # Trigger fresh analysis
                st.session_state.analyzed_ticker = refresh_ticker
                st.session_state.analysis_data = None
                st.session_state.page = 'Analysis'
                st.rerun()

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
