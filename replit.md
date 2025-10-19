# Stock Options Analysis Dashboard

## Overview

This is a beginner-friendly stock and options analysis platform built with Streamlit that provides real-time financial data analysis, simple option trade recommendations, and AI-powered market insights. The application fetches stock market data using the yfinance API, performs quantitative analysis on options contracts including Greeks calculations, and leverages GPT-4o to generate beginner-friendly trade recommendations focused on basic calls and puts. Users can analyze individual stocks, maintain a watchlist with cached reports to avoid re-running analysis, compare multiple securities, explore advanced options strategies, and export detailed analysis reports as PDFs.

**Key Focus:** Beginner-friendly interface with simple option trade recommendations. Trade ideas focus on basic put/call purchases suitable for accounts without advanced options trading permissions.

## User Preferences

Preferred communication style: Simple, everyday language.
User knowledge level: Beginner in options trading - prefers simple explanations
Account limitations: Basic options account (simple calls/puts only, no advanced spreads)

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework for rapid prototyping and interactive dashboards
- **Layout**: Multi-page application with sidebar navigation supporting Analysis, Watchlist, and Compare pages
- **Visualization**: Plotly library for interactive charts including candlestick price charts, options chain visualizations, P/L diagrams for strategies, and volatility surfaces
- **State Management**: Streamlit session state for maintaining user data across page interactions and preserving analysis results

### Backend Architecture
- **Data Layer**: Modular utility classes organized in the `utils/` directory, each handling specific domain responsibilities
- **Stock Data**: `DataFetcher` class manages yfinance API interactions for stock quotes, historical prices, financial statements (income statement, balance sheet, cash flow), and options chain data
- **Options Analytics**: `OptionsAnalyzer` class performs quantitative calculations including historical volatility (30-day rolling), implied volatility aggregation, Greeks computation (delta, gamma, theta, vega, rho), and option contract ranking by volume/open interest
- **AI Analysis**: `GPTAnalyzer` class interfaces with OpenAI's GPT-4o API to generate:
  - Comprehensive stock analysis covering outlook, financial health, market sentiment, and competitive positioning
  - **Simple beginner-friendly option trade recommendations** for basic calls and puts only
  - Clear explanations of profit scenarios, risks, and maximum loss for each trade idea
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