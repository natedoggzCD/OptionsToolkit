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
    
    def get_option_contract_symbol(self, ticker, expiration, strike, option_type):
        """Get the contract symbol for a specific option with validation"""
        try:
            # Validate inputs
            if not ticker or not expiration or strike is None or not option_type:
                print(f"Invalid inputs: ticker={ticker}, expiration={expiration}, strike={strike}, option_type={option_type}")
                return None
            
            # Ensure option_type is lowercase
            option_type = option_type.lower()
            if option_type not in ['call', 'put']:
                print(f"Invalid option_type: {option_type}. Must be 'call' or 'put'")
                return None
            
            stock = yf.Ticker(ticker)
            option_chain = stock.option_chain(expiration)
            
            # Select the appropriate chain based on option type
            options = option_chain.calls if option_type == 'call' else option_chain.puts
            
            if options.empty:
                print(f"No {option_type} options found for {ticker} expiring {expiration}")
                return None
            
            # Find options with exact strike match
            # Convert strike to float for comparison
            strike_float = float(strike)
            option_data = options[options['strike'] == strike_float]
            
            if option_data.empty:
                # Try with tolerance for floating point comparison
                tolerance = 0.01
                option_data = options[abs(options['strike'] - strike_float) < tolerance]
                
                if option_data.empty:
                    print(f"No {option_type} option found with strike ${strike} for {ticker} expiring {expiration}")
                    print(f"Available strikes: {sorted(options['strike'].unique())}")
                    return None
            
            # Get the contract symbol from the first matching option
            contract_symbol = option_data.iloc[0]['contractSymbol']
            print(f"Found contract: {contract_symbol} for {ticker} {strike} {option_type} expiring {expiration}")
            return contract_symbol
            
        except Exception as e:
            print(f"Error getting contract symbol for {ticker} {strike} {option_type} {expiration}: {e}")
            return None
    
    def get_options_history(self, ticker, option_type, strike, expiration, period="14d"):
        """Fetch historical OHLC data for a specific option contract with improved error handling"""
        try:
            # Validate inputs
            if not all([ticker, option_type, strike, expiration]):
                print(f"Missing required parameters for options history")
                return pd.DataFrame()
            
            # Get the contract symbol with validation
            contract_symbol = self.get_option_contract_symbol(ticker, expiration, strike, option_type)
            
            if not contract_symbol:
                print(f"Could not find contract symbol for {ticker} ${strike} {option_type} expiring {expiration}")
                return pd.DataFrame()
            
            # Fetch historical data for the option contract
            option_ticker = yf.Ticker(contract_symbol)
            historical_data = option_ticker.history(period=period)
            
            if historical_data.empty:
                print(f"No historical data available for contract {contract_symbol}. This may be a newer contract.")
                return pd.DataFrame()
            
            print(f"Successfully retrieved {len(historical_data)} days of data for {contract_symbol}")
            return historical_data
            
        except Exception as e:
            print(f"Error fetching options history for {ticker} {strike} {option_type} {expiration}: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
