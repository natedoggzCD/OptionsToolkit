import pandas as pd
import numpy as np
from scipy.stats import norm
from scipy import optimize
import math
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class OptionsAnalyzer:
    """Handles options analysis calculations including Greeks"""
    
    def __init__(self):
        self.risk_free_rate = 0.05  # 5% risk-free rate assumption
    
    def calculate_key_metrics(self, hist_data, options_data):
        """Calculate key volatility, technical, and options metrics"""
        if hist_data.empty:
            return {}
        
        try:
            metrics = {}
            
            # Calculate historical volatility (30-day)
            returns = hist_data['Close'].pct_change().dropna()
            hist_volatility = returns.rolling(30).std().iloc[-1] * np.sqrt(252) * 100
            metrics['hist_volatility'] = hist_volatility
            
            # Calculate SMAs (Simple Moving Averages)
            if len(hist_data) >= 200:
                metrics['sma_20'] = hist_data['Close'].rolling(20).mean().iloc[-1]
                metrics['sma_50'] = hist_data['Close'].rolling(50).mean().iloc[-1]
                metrics['sma_200'] = hist_data['Close'].rolling(200).mean().iloc[-1]
                
                # Determine SMA trend
                current_price = hist_data['Close'].iloc[-1]
                if metrics['sma_20'] > metrics['sma_50']:
                    metrics['sma_trend'] = 'Bullish (SMA-20 > SMA-50)'
                elif metrics['sma_20'] < metrics['sma_50']:
                    metrics['sma_trend'] = 'Bearish (SMA-20 < SMA-50)'
                else:
                    metrics['sma_trend'] = 'Neutral'
            elif len(hist_data) >= 50:
                metrics['sma_20'] = hist_data['Close'].rolling(20).mean().iloc[-1]
                metrics['sma_50'] = hist_data['Close'].rolling(50).mean().iloc[-1]
                metrics['sma_200'] = None
                
                current_price = hist_data['Close'].iloc[-1]
                if metrics['sma_20'] > metrics['sma_50']:
                    metrics['sma_trend'] = 'Bullish (SMA-20 > SMA-50)'
                elif metrics['sma_20'] < metrics['sma_50']:
                    metrics['sma_trend'] = 'Bearish (SMA-20 < SMA-50)'
                else:
                    metrics['sma_trend'] = 'Neutral'
            else:
                metrics['sma_20'] = None
                metrics['sma_50'] = None
                metrics['sma_200'] = None
                metrics['sma_trend'] = 'Insufficient data'
            
            # Calculate RSI (Relative Strength Index)
            metrics['rsi'] = self._calculate_rsi(hist_data['Close'])
            
            # RSI interpretation
            rsi = metrics['rsi']
            if rsi is not None:
                if rsi > 70:
                    metrics['rsi_signal'] = f'Overbought (RSI={rsi:.1f})'
                elif rsi < 30:
                    metrics['rsi_signal'] = f'Oversold (RSI={rsi:.1f})'
                else:
                    metrics['rsi_signal'] = f'Neutral (RSI={rsi:.1f})'
            else:
                metrics['rsi_signal'] = 'Insufficient data'
            
            # Calculate average implied volatility if options data available
            if not options_data['calls'].empty and 'impliedVolatility' in options_data['calls'].columns:
                avg_iv_calls = options_data['calls']['impliedVolatility'].mean() * 100
                metrics['avg_iv_calls'] = avg_iv_calls
            
            if not options_data['puts'].empty and 'impliedVolatility' in options_data['puts'].columns:
                avg_iv_puts = options_data['puts']['impliedVolatility'].mean() * 100
                metrics['avg_iv_puts'] = avg_iv_puts
            
            # Calculate Put/Call Ratio by volume
            if (not options_data['calls'].empty and not options_data['puts'].empty and 
                'volume' in options_data['calls'].columns and 'volume' in options_data['puts'].columns):
                try:
                    total_call_volume = options_data['calls']['volume'].sum()
                    total_put_volume = options_data['puts']['volume'].sum()
                    
                    if total_call_volume > 0:
                        pcr = total_put_volume / total_call_volume
                        metrics['put_call_ratio'] = pcr
                        
                        # PCR interpretation
                        if pcr > 1.0:
                            metrics['pcr_signal'] = f'Bearish sentiment (PCR={pcr:.2f})'
                        elif pcr < 0.7:
                            metrics['pcr_signal'] = f'Bullish sentiment (PCR={pcr:.2f})'
                        else:
                            metrics['pcr_signal'] = f'Neutral sentiment (PCR={pcr:.2f})'
                    else:
                        metrics['put_call_ratio'] = None
                        metrics['pcr_signal'] = 'Insufficient volume data'
                except Exception as e:
                    print(f"Error calculating PCR: {e}")
                    metrics['put_call_ratio'] = None
                    metrics['pcr_signal'] = 'Data unavailable'
            else:
                metrics['put_call_ratio'] = None
                metrics['pcr_signal'] = 'Data unavailable'
            
            return metrics
            
        except Exception as e:
            print(f"Error calculating key metrics: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def _calculate_rsi(self, prices, period=14):
        """Calculate Relative Strength Index"""
        try:
            if len(prices) < period + 1:
                return None
            
            # Calculate price changes
            delta = prices.diff()
            
            # Separate gains and losses
            gains = delta.where(delta > 0, 0)
            losses = -delta.where(delta < 0, 0)
            
            # Calculate average gains and losses
            avg_gains = gains.rolling(window=period).mean()
            avg_losses = losses.rolling(window=period).mean()
            
            # Calculate RS and RSI
            rs = avg_gains / avg_losses
            rsi = 100 - (100 / (1 + rs))
            
            return rsi.iloc[-1]
            
        except Exception as e:
            print(f"Error calculating RSI: {e}")
            return None
    
    def get_top_options(self, options_data, top_n=3):
        """Get top N nearest expiring options with highest volume/open interest"""
        top_options = {'calls': [], 'puts': []}
        
        try:
            for option_type in ['calls', 'puts']:
                df = options_data[option_type]
                
                if df.empty:
                    continue
                
                # Sort by expiration date (nearest first) then by volume/open interest
                df = df.copy()
                df['expiration'] = pd.to_datetime(df['expiration'])
                df = df.sort_values(['expiration', 'volume'], ascending=[True, False])
                
                # Get top options
                selected_options = []
                for _, row in df.head(top_n).iterrows():
                    option_info = {
                        'strike': row.get('strike', 0),
                        'lastPrice': row.get('lastPrice', 0),
                        'bid': row.get('bid', 0),
                        'ask': row.get('ask', 0),
                        'volume': row.get('volume', 0),
                        'openInterest': row.get('openInterest', 0),
                        'impliedVolatility': row.get('impliedVolatility', 0),
                        'expiration': row.get('expiration', '')
                    }
                    selected_options.append(option_info)
                
                top_options[option_type] = selected_options
            
            return top_options
            
        except Exception as e:
            print(f"Error getting top options: {e}")
            return {'calls': [], 'puts': []}
    
    def black_scholes(self, S, K, T, r, sigma, option_type='call'):
        """Calculate Black-Scholes option price"""
        try:
            if T <= 0 or sigma <= 0:
                return 0
            
            d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
            d2 = d1 - sigma * np.sqrt(T)
            
            if option_type == 'call':
                price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
            else:  # put
                price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
            
            return max(price, 0)
            
        except Exception:
            return 0
    
    def calculate_greeks(self, options_list, current_price):
        """Calculate Greeks for given options"""
        greeks_data = []
        
        try:
            for option in options_list:
                strike = option.get('strike', 0)
                expiration = option.get('expiration', '')
                iv = option.get('impliedVolatility', 0)
                option_price = option.get('lastPrice', 0)
                
                # Calculate time to expiration in years
                if isinstance(expiration, str):
                    exp_date = pd.to_datetime(expiration)
                else:
                    exp_date = expiration
                
                today = datetime.now()
                T = (exp_date - today).days / 365.0
                
                if T <= 0 or iv <= 0 or strike <= 0:
                    continue
                
                # Calculate Greeks
                greeks = self._calculate_option_greeks(
                    current_price, strike, T, self.risk_free_rate, iv
                )
                
                greeks_result = {
                    'Strike': strike,
                    'Expiration': expiration,
                    'Price': option_price,
                    'Delta': greeks.get('delta', 0),
                    'Gamma': greeks.get('gamma', 0),
                    'Theta': greeks.get('theta', 0),
                    'Vega': greeks.get('vega', 0),
                    'Rho': greeks.get('rho', 0)
                }
                
                greeks_data.append(greeks_result)
            
            return greeks_data
            
        except Exception as e:
            print(f"Error calculating Greeks: {e}")
            return []
    
    def _calculate_option_greeks(self, S, K, T, r, sigma, option_type='call'):
        """Calculate all Greeks for an option"""
        try:
            if T <= 0 or sigma <= 0:
                return {'delta': 0, 'gamma': 0, 'theta': 0, 'vega': 0, 'rho': 0}
            
            d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
            d2 = d1 - sigma * np.sqrt(T)
            
            # Delta
            if option_type == 'call':
                delta = norm.cdf(d1)
            else:
                delta = norm.cdf(d1) - 1
            
            # Gamma (same for calls and puts)
            gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
            
            # Theta
            theta_part1 = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T))
            if option_type == 'call':
                theta_part2 = -r * K * np.exp(-r * T) * norm.cdf(d2)
                theta = (theta_part1 + theta_part2) / 365  # Daily theta
            else:
                theta_part2 = r * K * np.exp(-r * T) * norm.cdf(-d2)
                theta = (theta_part1 + theta_part2) / 365  # Daily theta
            
            # Vega (same for calls and puts)
            vega = S * norm.pdf(d1) * np.sqrt(T) / 100  # Per 1% change in volatility
            
            # Rho
            if option_type == 'call':
                rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100  # Per 1% change in interest rate
            else:
                rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100
            
            return {
                'delta': delta,
                'gamma': gamma,
                'theta': theta,
                'vega': vega,
                'rho': rho
            }
            
        except Exception as e:
            print(f"Error in Greeks calculation: {e}")
            return {'delta': 0, 'gamma': 0, 'theta': 0, 'vega': 0, 'rho': 0}
