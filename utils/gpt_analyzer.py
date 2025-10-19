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
