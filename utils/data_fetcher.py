import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class DataFetcher:
    """Handles all data fetching operations using yfinance"""
    
    def __init__(self):
        pass
    
    def validate_ticker(self, ticker):
        """Validate if ticker exists and has data"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return bool(info and info.get('symbol'))
        except:
            return False
    
    def get_stock_info(self, ticker):
        """Fetch basic stock information"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return info
        except Exception as e:
            print(f"Error fetching stock info: {e}")
            return {}
    
    def get_financial_data(self, ticker):
        """Fetch financial statements"""
        try:
            stock = yf.Ticker(ticker)
            
            # Get financial statements
            income_stmt = stock.financials
            balance_sheet = stock.balance_sheet
            cash_flow = stock.cashflow
            
            # Format the data for better display
            financial_data = {
                'income_stmt': income_stmt.T if not income_stmt.empty else pd.DataFrame(),
                'balance_sheet': balance_sheet.T if not balance_sheet.empty else pd.DataFrame(),
                'cash_flow': cash_flow.T if not cash_flow.empty else pd.DataFrame()
            }
            
            return financial_data
            
        except Exception as e:
            print(f"Error fetching financial data: {e}")
            return {
                'income_stmt': pd.DataFrame(),
                'balance_sheet': pd.DataFrame(),
                'cash_flow': pd.DataFrame()
            }
    
    def get_historical_data(self, ticker, period="1y"):
        """Fetch historical price data"""
        try:
            stock = yf.Ticker(ticker)
            hist_data = stock.history(period=period)
            return hist_data
        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return pd.DataFrame()
    
    def get_options_data(self, ticker):
        """Fetch options chain data"""
        try:
            stock = yf.Ticker(ticker)
            
            # Get available expiration dates
            expirations = stock.options
            
            if not expirations:
                return {'calls': pd.DataFrame(), 'puts': pd.DataFrame(), 'expirations': []}
            
            # Get options data for nearest expiration dates (up to 3)
            all_calls = []
            all_puts = []
            
            for exp_date in expirations[:3]:  # Get first 3 expiration dates
                try:
                    option_chain = stock.option_chain(exp_date)
                    
                    # Add expiration date to the data
                    calls = option_chain.calls.copy()
                    puts = option_chain.puts.copy()
                    
                    calls['expiration'] = exp_date
                    puts['expiration'] = exp_date
                    
                    all_calls.append(calls)
                    all_puts.append(puts)
                    
                except Exception as e:
                    print(f"Error fetching options for {exp_date}: {e}")
                    continue
            
            # Combine all data
            combined_calls = pd.concat(all_calls, ignore_index=True) if all_calls else pd.DataFrame()
            combined_puts = pd.concat(all_puts, ignore_index=True) if all_puts else pd.DataFrame()
            
            return {
                'calls': combined_calls,
                'puts': combined_puts,
                'expirations': expirations
            }
            
        except Exception as e:
            print(f"Error fetching options data: {e}")
            return {'calls': pd.DataFrame(), 'puts': pd.DataFrame(), 'expirations': []}
    
    def get_options_history(self, ticker, option_type, strike, expiration, period="5d"):
        """Fetch historical data for specific options (if available)"""
        try:
            # This is limited by yfinance capabilities
            # Historical options data is not easily available through yfinance
            # Return empty DataFrame as placeholder
            return pd.DataFrame()
        except Exception as e:
            print(f"Error fetching options history: {e}")
            return pd.DataFrame()
