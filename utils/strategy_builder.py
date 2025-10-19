import numpy as np
import pandas as pd
from datetime import datetime

class StrategyBuilder:
    """Handles options strategy building and P/L calculations"""
    
    def __init__(self):
        self.strategy_types = {
            'bull_call_spread': 'Bull Call Spread',
            'bear_put_spread': 'Bear Put Spread',
            'long_straddle': 'Long Straddle',
            'short_straddle': 'Short Straddle',
            'long_strangle': 'Long Strangle',
            'short_strangle': 'Short Strangle',
            'iron_condor': 'Iron Condor',
            'butterfly_spread': 'Butterfly Spread'
        }
    
    def get_strategy_types(self):
        """Get available strategy types"""
        return self.strategy_types
    
    def calculate_bull_call_spread(self, lower_strike, upper_strike, lower_premium, 
                                   upper_premium, current_price, price_range=None):
        """Calculate P/L for bull call spread (buy lower strike call, sell higher strike call)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Long call at lower strike
        long_call_pnl = np.maximum(price_range - lower_strike, 0) - lower_premium
        
        # Short call at upper strike
        short_call_pnl = upper_premium - np.maximum(price_range - upper_strike, 0)
        
        # Total P/L
        total_pnl = long_call_pnl + short_call_pnl
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': np.max(total_pnl),
            'max_loss': np.min(total_pnl),
            'breakeven': self._find_breakeven(price_range, total_pnl),
            'cost': lower_premium - upper_premium
        }
    
    def calculate_bear_put_spread(self, lower_strike, upper_strike, lower_premium,
                                  upper_premium, current_price, price_range=None):
        """Calculate P/L for bear put spread (buy higher strike put, sell lower strike put)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Long put at upper strike
        long_put_pnl = np.maximum(upper_strike - price_range, 0) - upper_premium
        
        # Short put at lower strike
        short_put_pnl = lower_premium - np.maximum(lower_strike - price_range, 0)
        
        # Total P/L
        total_pnl = long_put_pnl + short_put_pnl
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': np.max(total_pnl),
            'max_loss': np.min(total_pnl),
            'breakeven': self._find_breakeven(price_range, total_pnl),
            'cost': upper_premium - lower_premium
        }
    
    def calculate_long_straddle(self, strike, call_premium, put_premium, current_price, 
                                price_range=None):
        """Calculate P/L for long straddle (buy call and put at same strike)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Long call
        long_call_pnl = np.maximum(price_range - strike, 0) - call_premium
        
        # Long put
        long_put_pnl = np.maximum(strike - price_range, 0) - put_premium
        
        # Total P/L
        total_pnl = long_call_pnl + long_put_pnl
        
        total_cost = call_premium + put_premium
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': float('inf'),  # Unlimited upside
            'max_loss': -total_cost,
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': total_cost
        }
    
    def calculate_short_straddle(self, strike, call_premium, put_premium, current_price,
                                 price_range=None):
        """Calculate P/L for short straddle (sell call and put at same strike)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Short call
        short_call_pnl = call_premium - np.maximum(price_range - strike, 0)
        
        # Short put
        short_put_pnl = put_premium - np.maximum(strike - price_range, 0)
        
        # Total P/L
        total_pnl = short_call_pnl + short_put_pnl
        
        total_credit = call_premium + put_premium
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': total_credit,
            'max_loss': float('-inf'),  # Unlimited downside risk
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': -total_credit  # Credit received
        }
    
    def calculate_long_strangle(self, call_strike, put_strike, call_premium, put_premium,
                                current_price, price_range=None):
        """Calculate P/L for long strangle (buy OTM call and OTM put)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Long call (higher strike)
        long_call_pnl = np.maximum(price_range - call_strike, 0) - call_premium
        
        # Long put (lower strike)
        long_put_pnl = np.maximum(put_strike - price_range, 0) - put_premium
        
        # Total P/L
        total_pnl = long_call_pnl + long_put_pnl
        
        total_cost = call_premium + put_premium
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': float('inf'),  # Unlimited upside
            'max_loss': -total_cost,
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': total_cost
        }
    
    def calculate_short_strangle(self, call_strike, put_strike, call_premium, put_premium,
                                 current_price, price_range=None):
        """Calculate P/L for short strangle (sell OTM call and OTM put)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Short call (higher strike)
        short_call_pnl = call_premium - np.maximum(price_range - call_strike, 0)
        
        # Short put (lower strike)
        short_put_pnl = put_premium - np.maximum(put_strike - price_range, 0)
        
        # Total P/L
        total_pnl = short_call_pnl + short_put_pnl
        
        total_credit = call_premium + put_premium
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': total_credit,
            'max_loss': float('-inf'),  # Unlimited downside risk
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': -total_credit  # Credit received
        }
    
    def calculate_iron_condor(self, put_long_strike, put_short_strike, call_short_strike,
                              call_long_strike, put_long_premium, put_short_premium,
                              call_short_premium, call_long_premium, current_price,
                              price_range=None):
        """Calculate P/L for iron condor (sell put spread + sell call spread)"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        # Put spread (short higher strike, long lower strike)
        put_spread_pnl = (put_short_premium - np.maximum(put_short_strike - price_range, 0) +
                         (-put_long_premium + np.maximum(put_long_strike - price_range, 0)))
        
        # Call spread (short lower strike, long higher strike)
        call_spread_pnl = (call_short_premium - np.maximum(price_range - call_short_strike, 0) +
                          (-call_long_premium + np.maximum(price_range - call_long_strike, 0)))
        
        # Total P/L
        total_pnl = put_spread_pnl + call_spread_pnl
        
        total_credit = (put_short_premium + call_short_premium - 
                       put_long_premium - call_long_premium)
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': total_credit,
            'max_loss': np.min(total_pnl),
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': -total_credit
        }
    
    def calculate_butterfly_spread(self, lower_strike, middle_strike, upper_strike,
                                   lower_premium, middle_premium, upper_premium,
                                   current_price, option_type='call', price_range=None):
        """Calculate P/L for butterfly spread"""
        if price_range is None:
            price_range = np.linspace(current_price * 0.7, current_price * 1.3, 100)
        
        if option_type == 'call':
            # Buy 1 lower strike call
            lower_pnl = np.maximum(price_range - lower_strike, 0) - lower_premium
            
            # Sell 2 middle strike calls
            middle_pnl = 2 * (middle_premium - np.maximum(price_range - middle_strike, 0))
            
            # Buy 1 upper strike call
            upper_pnl = np.maximum(price_range - upper_strike, 0) - upper_premium
        else:  # put
            # Buy 1 upper strike put
            upper_pnl = np.maximum(upper_strike - price_range, 0) - upper_premium
            
            # Sell 2 middle strike puts
            middle_pnl = 2 * (middle_premium - np.maximum(middle_strike - price_range, 0))
            
            # Buy 1 lower strike put
            lower_pnl = np.maximum(lower_strike - price_range, 0) - lower_premium
        
        # Total P/L
        total_pnl = lower_pnl + middle_pnl + upper_pnl
        
        total_cost = lower_premium + upper_premium - 2 * middle_premium
        
        return {
            'price_range': price_range,
            'pnl': total_pnl,
            'max_profit': np.max(total_pnl),
            'max_loss': np.min(total_pnl),
            'breakeven': self._find_all_breakevens(price_range, total_pnl),
            'cost': total_cost
        }
    
    def _find_breakeven(self, price_range, pnl):
        """Find breakeven price (where P/L crosses zero)"""
        try:
            # Find where P/L crosses zero
            zero_crossings = np.where(np.diff(np.sign(pnl)))[0]
            if len(zero_crossings) > 0:
                return float(price_range[zero_crossings[0]])
            return None
        except:
            return None
    
    def _find_all_breakevens(self, price_range, pnl):
        """Find all breakeven prices"""
        try:
            breakevens = []
            zero_crossings = np.where(np.diff(np.sign(pnl)))[0]
            for idx in zero_crossings:
                breakevens.append(float(price_range[idx]))
            return breakevens if breakevens else None
        except:
            return None
