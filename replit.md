# Stock Options Analysis Dashboard

## Overview

This is a stock and options analysis platform built with Streamlit that provides real-time financial data analysis and AI-powered professional equity research reports. The application fetches stock market data using the yfinance API, performs quantitative analysis on options contracts including Greeks calculations, and leverages GPT-4o to generate institutional-quality research reports with structured sections, tables, and actionable recommendations. Users can analyze individual stocks, maintain a watchlist with cached reports to avoid re-running analysis, explore advanced options strategies for educational purposes, view 14-day price history for specific option contracts, and export detailed analysis reports as PDFs.

**Key Focus:** Professional equity research format with structured analysis sections, comprehensive risk assessment, and clear Buy/Hold/Avoid recommendations based on fundamental, technical, and options data.

## User Preferences

Preferred communication style: Simple, everyday language.
Report format preference: Professional equity research style with structured tables and clear sections
Analysis focus: Comprehensive fundamental and technical analysis with actionable investment recommendations

## Recent Updates (November 15, 2025)

**Text Formatting Fix:**
- Fixed LaTeX/math rendering artifacts by switching from `st.markdown()` to `st.text()` for Executive Summary and Technical Landscape sections
- Added `strip_latex_delimiters()` function to remove $, \(, \), \[, \] characters from all GPT-generated content
- Applied sanitization to all tables (Quick Facts, Financial Health, Catalysts, Risks) to prevent rendering issues

**Data Provenance & Timestamps:**
- Added proper timestamp capture at analysis start using UTC timezone (fixes cached report timestamp issues)
- Added "Data Sources & Timestamps" expandable section showing:
  - Analysis generation timestamp (UTC format)
  - Last market data date
  - Financial statement dates
  - Data source attribution (Yahoo Finance, GPT-4o Search Preview)
  - Verification guidance for users
- Timestamps now correctly reflect when analysis was performed, not when it's displayed

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework for rapid prototyping and interactive dashboards
- **Layout**: Multi-page application with sidebar navigation supporting Analysis, Watchlist, and Compare pages
- **Visualization**: Plotly library for interactive charts including candlestick price charts, options chain visualizations, P/L diagrams for strategies, and volatility surfaces
- **State Management**: Streamlit session state for maintaining user data across page interactions and preserving analysis results

### Backend Architecture
- **Data Layer**: Modular utility classes organized in the `utils/` directory, each handling specific domain responsibilities
- **Stock Data**: `DataFetcher` class manages yfinance API interactions for stock quotes, historical prices, financial statements (income statement, balance sheet, cash flow), and options chain data
- **Options Analytics**: `OptionsAnalyzer` class performs quantitative calculations including:
  - Historical volatility (30-day rolling)
  - Implied volatility aggregation
  - Technical indicators: SMA-20, SMA-50, SMA-200 with trend analysis (Bullish/Bearish/Neutral)
  - RSI (Relative Strength Index) with overbought/oversold signals
  - Put/Call Ratio (PCR) by volume with sentiment interpretation
  - Greeks computation (delta, gamma, theta, vega, rho)
  - Option contract ranking by volume/open interest
- **AI Analysis**: `GPTAnalyzer` class interfaces with OpenAI's GPT-4o Search Preview API to generate comprehensive, institutional-grade equity research reports with real-time web search for recent news and market developments. The upgraded system provides:
  - **Enhanced Analysis Depth**: 8000 token output limit for detailed reports (doubled from previous 4000)
  - **Real-time Market Intelligence**: Web search with "high" context for recent earnings, analyst updates, breaking news, and industry trends
  - **Institutional-Quality Prompts**: Senior analyst persona with comprehensive analysis requirements
  - **Detailed Structure**: 4+ catalysts, 4+ risks, comprehensive technical analysis, and thorough rationales
  - **Actionable Insights**: Specific price levels, position sizing, and timing recommendations
  
  Report features include:
  - **Executive Summary**: 2-3 sentence overview of investment thesis and current trend
  - **Quick Facts Table**: Key metrics including debt ratios, cash position, technical trends, options sentiment, and valuation
  - **Financial Health Snapshot**: Structured analysis of leverage, liquidity, profitability, and cash flow with current values, trends, and interpretations
  - **Technical & Options Landscape**: Analysis of SMA crossovers, RSI levels, and options activity (PCR, IV)
  - **Catalysts Table**: Potential upside catalysts with timing and significance
  - **Risks Table**: Key risks with impact assessment and mitigation strategies
  - **Recommendation**: Color-coded rating (Buy/Hold/Neutral/Avoid) with rationale, watch items, and potential actions
  - **Bottom Line**: Concise final takeaway summarizing the investment opportunity or risk
- **Strategy Building**: `StrategyBuilder` class implements options strategy logic for common multi-leg strategies (bull/bear spreads, straddles, strangles, iron condors, butterflies) with P/L calculation across price ranges (for educational purposes)
- **Visualization**: `OptionsVisualizer` class centralizes all Plotly chart generation to maintain consistent styling and reusable components

### Data Storage Solutions
- **Database**: PostgreSQL database accessed via psycopg2 driver
- **Schema**: 
  - `watchlist` table: Stores tickers user has searched/analyzed with notes and timestamps
  - `saved_reports` table: Caches complete analysis results in JSONB format to avoid re-running expensive API calls
- **Connection Management**: Context manager pattern for automatic connection handling, transaction commits, and rollbacks on errors
- **Query Interface**: RealDictCursor for dictionary-based result sets enabling cleaner data handling in application code
- **Report Caching**: Analysis results automatically saved to database after each search, allowing instant retrieval of cached reports

### Authentication and Authorization
- **Current State**: No authentication mechanism implemented - application assumes single-user deployment or trusted environment
- **Database Access**: Relies on DATABASE_URL environment variable for connection credentials
- **API Keys**: OpenAI API key stored in environment variables without user-level access control

### External Dependencies

**APIs and Services:**
- **yfinance**: Primary data source for real-time stock quotes, historical price data, financial statements, and options chains; free tier with rate limiting considerations
- **OpenAI GPT-4o**: AI analysis engine for generating natural language insights; requires API key and incurs usage-based costs
- **PostgreSQL**: Relational database for persistent storage of portfolios, positions, and alerts; requires DATABASE_URL environment variable

**Key Python Libraries:**
- **streamlit**: Web application framework
- **pandas/numpy**: Data manipulation and numerical computing
- **plotly**: Interactive visualization library
- **scipy**: Scientific computing for options pricing mathematics (Black-Scholes, optimization)
- **reportlab**: PDF generation for exporting analysis reports
- **psycopg2**: PostgreSQL database adapter with dictionary cursor support

**Environment Configuration:**
- `DATABASE_URL`: PostgreSQL connection string (required)
- `OPENAI_API_KEY`: OpenAI API authentication (required for AI analysis features)

**Data Flow:**
1. User inputs ticker symbol → DataFetcher validates and retrieves market data from yfinance
2. Raw data flows to OptionsAnalyzer for quantitative metrics → Results stored in session state
3. Processed data and metrics sent to GPTAnalyzer for AI commentary → JSON response parsed
4. OptionsVisualizer creates interactive charts from combined data
5. User actions on Portfolio/Alerts pages trigger Database operations for persistence
6. Export functionality generates PDF via PDFExporter combining all analysis components