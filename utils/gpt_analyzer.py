import json
import os
from openai import OpenAI

class GPTAnalyzer:
    """Handles GPT-4o analysis for stock and options insights"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o"
    
    def generate_comprehensive_analysis(self, ticker, stock_info, financial_data, options_data, key_metrics):
        """Generate comprehensive GPT-4o powered analysis"""
        
        try:
            # Prepare data summary for GPT
            data_summary = self._prepare_data_summary(ticker, stock_info, financial_data, options_data, key_metrics)
            
            # Generate analysis
            analysis_prompt = f"""
            Analyze the following stock and options data for {ticker} and provide comprehensive insights.
            
            Data Summary:
            {data_summary}
            
            Please provide analysis in the following JSON format:
            {{
                "stock_outlook": "Detailed analysis of overall stock outlook and future prospects (2-3 sentences)",
                "financial_health": "Assessment of financial health based on available financial data (2-3 sentences)",
                "sentiment_analysis": "Market sentiment analysis based on financial performance and options activity (2-3 sentences)",
                "market_positioning": "Analysis of market position and competitive standing (2-3 sentences)",
                "volatility_analysis": "Interpretation of volatility metrics and what they indicate (2-3 sentences)",
                "greeks_explanation_calls": "Practical explanation of what the call options Greeks mean for traders (2-3 sentences)",
                "greeks_explanation_puts": "Practical explanation of what the put options Greeks mean for traders (2-3 sentences)"
            }}
            
            Focus on actionable insights and avoid generic statements. Be specific about what the data indicates.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional financial analyst with expertise in stocks and options trading. Provide clear, actionable insights based on the data provided."},
                    {"role": "user", "content": analysis_prompt}
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=4096
            )
            
            analysis_result = json.loads(response.choices[0].message.content)
            return analysis_result
            
        except Exception as e:
            print(f"Error generating GPT analysis: {e}")
            return self._get_fallback_analysis()
    
    def _prepare_data_summary(self, ticker, stock_info, financial_data, options_data, key_metrics):
        """Prepare a concise data summary for GPT analysis"""
        
        summary_parts = []
        
        # Basic stock info
        if stock_info:
            current_price = stock_info.get('currentPrice', 'N/A')
            market_cap = stock_info.get('marketCap', 'N/A')
            pe_ratio = stock_info.get('forwardPE', 'N/A')
            beta = stock_info.get('beta', 'N/A')
            
            market_cap_str = f"${market_cap:,}" if market_cap != 'N/A' else 'N/A'
            summary_parts.append(f"Stock Info: Price=${current_price}, Market Cap={market_cap_str}, P/E={pe_ratio}, Beta={beta}")
        
        # Financial highlights
        if financial_data and not financial_data['income_stmt'].empty:
            try:
                income_stmt = financial_data['income_stmt']
                latest_revenue = income_stmt.iloc[0].get('Total Revenue', 'N/A') if 'Total Revenue' in income_stmt.columns else 'N/A'
                latest_net_income = income_stmt.iloc[0].get('Net Income', 'N/A') if 'Net Income' in income_stmt.columns else 'N/A'
                
                revenue_str = f"${latest_revenue:,}" if latest_revenue != 'N/A' else 'N/A'
                income_str = f"${latest_net_income:,}" if latest_net_income != 'N/A' else 'N/A'
                summary_parts.append(f"Latest Financials: Revenue={revenue_str}, Net Income={income_str}")
            except:
                pass
        
        # Key metrics
        if key_metrics:
            hist_vol = key_metrics.get('hist_volatility', 'N/A')
            avg_iv_calls = key_metrics.get('avg_iv_calls', 'N/A')
            avg_iv_puts = key_metrics.get('avg_iv_puts', 'N/A')
            
            hist_vol_str = f"{hist_vol:.2f}%" if hist_vol != 'N/A' else 'N/A'
            iv_calls_str = f"{avg_iv_calls:.2f}%" if avg_iv_calls != 'N/A' else 'N/A'
            iv_puts_str = f"{avg_iv_puts:.2f}%" if avg_iv_puts != 'N/A' else 'N/A'
            summary_parts.append(f"Volatility: Historical={hist_vol_str}, Avg IV Calls={iv_calls_str}, Avg IV Puts={iv_puts_str}")
        
        # Options activity
        if options_data:
            calls_count = len(options_data['calls']) if not options_data['calls'].empty else 0
            puts_count = len(options_data['puts']) if not options_data['puts'].empty else 0
            
            if calls_count > 0 or puts_count > 0:
                summary_parts.append(f"Options Activity: {calls_count} call options, {puts_count} put options available")
        
        return " | ".join(summary_parts) if summary_parts else f"Limited data available for {ticker}"
    
    def generate_simple_trade_recommendations(self, ticker, stock_info, options_data, key_metrics, top_calls, top_puts):
        """Generate simple, beginner-friendly option trade recommendations (basic puts/calls only)"""
        
        try:
            # Prepare options summary
            options_summary = self._prepare_options_summary(ticker, stock_info, options_data, key_metrics, top_calls, top_puts)
            
            trade_prompt = f"""
            You are helping a beginner options trader who only has access to BASIC put and call options (no spreads, no advanced strategies).
            
            Stock: {ticker}
            Current Data:
            {options_summary}
            
            Based on this data, provide 1-2 simple trade recommendations using ONLY basic calls or puts.
            
            Return your response in the following JSON format:
            {{
                "recommendation_1": {{
                    "action": "Buy Call" or "Buy Put",
                    "strike_price": actual strike price from the options data,
                    "expiration": expiration date from the options data,
                    "reasoning": "Clear explanation for a beginner (2-3 sentences) - explain why this trade makes sense",
                    "profit_scenario": "When does this make money? (1-2 sentences)",
                    "risk_explanation": "What's the risk? (1-2 sentences)",
                    "max_loss": "Maximum amount you can lose",
                    "beginner_tip": "One practical tip for executing this trade"
                }},
                "recommendation_2": {{
                    "action": "Buy Call" or "Buy Put",
                    "strike_price": actual strike price,
                    "expiration": expiration date,
                    "reasoning": "Clear explanation (2-3 sentences)",
                    "profit_scenario": "When does this make money? (1-2 sentences)",
                    "risk_explanation": "What's the risk? (1-2 sentences)",
                    "max_loss": "Maximum amount you can lose",
                    "beginner_tip": "One practical tip"
                }},
                "overall_strategy": "Brief overall guidance for beginners (2-3 sentences)"
            }}
            
            IMPORTANT RULES:
            - ONLY recommend basic "Buy Call" or "Buy Put" trades (no selling, no spreads)
            - Use actual strike prices and expirations from the provided options data
            - Keep explanations simple - assume the trader is learning
            - Focus on risk management - emphasize that options can expire worthless
            - Provide realistic profit/loss scenarios
            - If the data doesn't support a good trade, say so clearly
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a patient options trading educator helping beginners. Keep explanations simple and focus on risk management. Only suggest basic call/put purchases."},
                    {"role": "user", "content": trade_prompt}
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=4096
            )
            
            trade_recommendations = json.loads(response.choices[0].message.content)
            return trade_recommendations
            
        except Exception as e:
            print(f"Error generating trade recommendations: {e}")
            return self._get_fallback_recommendations()
    
    def _prepare_options_summary(self, ticker, stock_info, options_data, key_metrics, top_calls, top_puts):
        """Prepare options data summary for trade recommendations"""
        
        import pandas as pd
        
        summary_parts = []
        
        # Current stock price
        current_price = stock_info.get('currentPrice', 'N/A') if stock_info else 'N/A'
        summary_parts.append(f"Current Stock Price: ${current_price}")
        
        # Volatility
        if key_metrics:
            hist_vol = key_metrics.get('hist_volatility', 'N/A')
            avg_iv = key_metrics.get('avg_iv_calls', 'N/A')
            hist_vol_str = f"{hist_vol:.2f}%" if hist_vol != 'N/A' else 'N/A'
            avg_iv_str = f"{avg_iv:.2f}%" if avg_iv != 'N/A' else 'N/A'
            summary_parts.append(f"Volatility - Historical: {hist_vol_str}, Implied: {avg_iv_str}")
        
        # Top call options - ensure it's a DataFrame
        if top_calls is not None and isinstance(top_calls, pd.DataFrame) and not top_calls.empty:
            call_info = []
            for _, call in top_calls.iterrows():
                call_info.append(f"Strike ${call.get('strike', 'N/A')}, Exp {call.get('expiration', 'N/A')}, Last ${call.get('lastPrice', 'N/A')}, IV {call.get('impliedVolatility', 'N/A')}")
            summary_parts.append(f"Top Call Options:\n" + "\n".join(call_info[:3]))
        
        # Top put options - ensure it's a DataFrame
        if top_puts is not None and isinstance(top_puts, pd.DataFrame) and not top_puts.empty:
            put_info = []
            for _, put in top_puts.iterrows():
                put_info.append(f"Strike ${put.get('strike', 'N/A')}, Exp {put.get('expiration', 'N/A')}, Last ${put.get('lastPrice', 'N/A')}, IV {put.get('impliedVolatility', 'N/A')}")
            summary_parts.append(f"Top Put Options:\n" + "\n".join(put_info[:3]))
        
        return "\n".join(summary_parts)
    
    def _get_fallback_recommendations(self):
        """Return fallback recommendations if GPT call fails"""
        return {
            "recommendation_1": {
                "action": "N/A",
                "strike_price": "N/A",
                "expiration": "N/A",
                "reasoning": "Unable to generate recommendations due to API limitations. Please review the options data manually.",
                "profit_scenario": "Not available",
                "risk_explanation": "Not available",
                "max_loss": "Not available",
                "beginner_tip": "Always start with small positions when learning options trading."
            },
            "recommendation_2": {
                "action": "N/A",
                "strike_price": "N/A",
                "expiration": "N/A",
                "reasoning": "Unable to generate recommendations due to API limitations.",
                "profit_scenario": "Not available",
                "risk_explanation": "Not available",
                "max_loss": "Not available",
                "beginner_tip": "Never risk more than you can afford to lose."
            },
            "overall_strategy": "Trade recommendations unavailable. Consider paper trading or consulting with a financial advisor before trading real money."
        }
    
    def _get_fallback_analysis(self):
        """Return fallback analysis if GPT call fails"""
        return {
            "stock_outlook": "Analysis unavailable due to API limitations. Please check the financial data and metrics manually.",
            "financial_health": "Financial health assessment requires manual review of the financial statements provided.",
            "sentiment_analysis": "Market sentiment analysis unavailable. Please review options volume and pricing trends.",
            "market_positioning": "Market position analysis unavailable. Consider reviewing competitor performance and market trends.",
            "volatility_analysis": "Volatility interpretation unavailable. Compare historical and implied volatility manually.",
            "greeks_explanation_calls": "Greeks analysis for calls unavailable. Review Delta, Gamma, Theta, and Vega values in the data.",
            "greeks_explanation_puts": "Greeks analysis for puts unavailable. Review Delta, Gamma, Theta, and Vega values in the data."
        }
