# Stock Options Analysis Dashboard

## Overview

This is a comprehensive stock and options analysis platform built with Streamlit that provides real-time financial data analysis, options trading insights, and AI-powered market commentary. The application fetches stock market data using the yfinance API, performs quantitative analysis on options contracts including Greeks calculations, and leverages GPT-4o to generate actionable trading insights. Users can analyze individual stocks, build and track portfolios, set up price alerts, compare multiple securities, construct options strategies with P/L visualization, and export detailed analysis reports as PDFs.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework for rapid prototyping and interactive dashboards
- **Layout**: Multi-page application with sidebar navigation supporting Analysis, Portfolio, Alerts, and Compare pages
- **Visualization**: Plotly library for interactive charts including candlestick price charts, options chain visualizations, P/L diagrams for strategies, and volatility surfaces
- **State Management**: Streamlit session state for maintaining user data across page interactions and preserving analysis results

### Backend Architecture
- **Data Layer**: Modular utility classes organized in the `utils/` directory, each handling specific domain responsibilities
- **Stock Data**: `DataFetcher` class manages yfinance API interactions for stock quotes, historical prices, financial statements (income statement, balance sheet, cash flow), and options chain data
- **Options Analytics**: `OptionsAnalyzer` class performs quantitative calculations including historical volatility (30-day rolling), implied volatility aggregation, Greeks computation (delta, gamma, theta, vega, rho), and option contract ranking by volume/open interest
- **AI Analysis**: `GPTAnalyzer` class interfaces with OpenAI's GPT-4o API to generate natural language insights covering stock outlook, financial health assessment, market sentiment, competitive positioning, and practical explanations of options Greeks
- **Strategy Building**: `StrategyBuilder` class implements options strategy logic for common multi-leg strategies (bull/bear spreads, straddles, strangles, iron condors, butterflies) with P/L calculation across price ranges
- **Visualization**: `OptionsVisualizer` class centralizes all Plotly chart generation to maintain consistent styling and reusable components

### Data Storage Solutions
- **Database**: PostgreSQL database accessed via psycopg2 driver
- **Schema**: Tables for portfolios (user-created collections), positions (individual holdings with entry prices and quantities), and alerts (price-based notifications)
- **Connection Management**: Context manager pattern for automatic connection handling, transaction commits, and rollbacks on errors
- **Query Interface**: RealDictCursor for dictionary-based result sets enabling cleaner data handling in application code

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