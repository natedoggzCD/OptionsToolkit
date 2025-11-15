import json
import os
from openai import OpenAI

class GPTAnalyzer:
    """Handles GPT-4o Search Preview analysis for stock and options insights with real-time web search and enhanced detail"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o-search-preview"
    
    def generate_comprehensive_analysis(self, ticker, stock_info, financial_data, options_data, key_metrics):
        """Generate comprehensive GPT-4o powered analysis in professional format"""
        
        try:
            # Prepare data summary for GPT
            data_summary = self._prepare_data_summary(ticker, stock_info, financial_data, options_data, key_metrics)
            
            # Generate analysis with structured format
            analysis_prompt = f"""
            Analyze the following stock and options data for {ticker} and provide a comprehensive equity research report.
            
            IMPORTANT: 
            1. Use the ACTUAL data provided below. Do NOT make up values or use generic placeholders.
            2. Search the web for recent news, earnings reports, analyst upgrades/downgrades, and market developments about {ticker} to enhance your analysis.
            3. Include recent market context and news events in the catalysts and risks sections.
            4. Reference specific recent news in your executive summary and recommendation if relevant.
            
            Data Summary:
            {data_summary}
            
            Please provide analysis in the following JSON format using the ACTUAL metrics provided above AND recent web search results:
            {{
                "executive_summary": "4-5 detailed sentences covering: (1) current stock performance and key technicals, (2) recent news/catalysts, (3) financial health assessment, (4) overall investment thesis with specific reasons",
                "quick_facts": {{
                    "debt_to_equity": "Value and brief comment",
                    "debt_to_assets": "Value and brief comment",
                    "net_debt": "Value in millions with percentage of assets",
                    "total_assets": "Value in millions",
                    "total_equity": "Value in millions",
                    "cash_position": "Value in millions with liquidity ratio if available",
                    "technical_trend": "SMA trend and RSI interpretation",
                    "options_sentiment": "PCR or IV interpretation or 'Data not available'",
                    "valuation_metrics": "P/E, P/S, or market cap summary or 'Data not available'"
                }},
                "financial_health": {{
                    "leverage": {{"metric": "D/E and D/A ratios", "trend": "QoQ/YoY or 'No trend data'", "interpretation": "Brief assessment"}},
                    "liquidity": {{"metric": "Current ratio or cash position", "trend": "QoQ/YoY or 'Unknown'", "interpretation": "Brief assessment"}},
                    "profitability": {{"metric": "Margin metrics if available", "trend": "QoQ/YoY or 'N/A'", "interpretation": "Brief assessment"}},
                    "cash_flow": {{"metric": "OCF/FCF if available", "trend": "QoQ/YoY or 'N/A'", "interpretation": "Brief assessment"}}
                }},
                "technical_options_landscape": "Comprehensive 5-6 sentence paragraph analyzing: (1) SMA trend analysis with specific crossover patterns, (2) RSI levels and momentum interpretation, (3) Options activity analysis including PCR interpretation and IV levels, (4) Volume trends and price action, (5) Key support/resistance levels based on technical data",
                "catalysts": [
                    {{"catalyst": "Specific catalyst from recent news or upcoming event", "why_matters": "Detailed 2-3 sentence explanation of potential impact on stock price and business fundamentals", "timing": "Specific date/quarter or 'Recent development with details'"}},
                    {{"catalyst": "Specific catalyst from recent news or upcoming event", "why_matters": "Detailed 2-3 sentence explanation of potential impact on stock price and business fundamentals", "timing": "Specific date/quarter or 'Recent development with details'"}},
                    {{"catalyst": "Specific catalyst from recent news or upcoming event", "why_matters": "Detailed 2-3 sentence explanation of potential impact on stock price and business fundamentals", "timing": "Specific date/quarter or 'Recent development with details'"}},
                    {{"catalyst": "Specific catalyst from recent news or upcoming event", "why_matters": "Detailed 2-3 sentence explanation of potential impact on stock price and business fundamentals", "timing": "Specific date/quarter or 'Recent development with details'"}}
                ],
                "risks": [
                    {{"risk": "Specific risk from recent news or fundamental analysis", "impact": "Detailed 2-3 sentence assessment of potential negative impact on stock performance, with quantitative estimates if possible", "mitigation": "Specific actionable strategies to manage or hedge this risk"}},
                    {{"risk": "Specific risk from recent news or fundamental analysis", "impact": "Detailed 2-3 sentence assessment of potential negative impact on stock performance, with quantitative estimates if possible", "mitigation": "Specific actionable strategies to manage or hedge this risk"}},
                    {{"risk": "Specific risk from recent news or fundamental analysis", "impact": "Detailed 2-3 sentence assessment of potential negative impact on stock performance, with quantitative estimates if possible", "mitigation": "Specific actionable strategies to manage or hedge this risk"}},
                    {{"risk": "Specific risk from recent news or fundamental analysis", "impact": "Detailed 2-3 sentence assessment of potential negative impact on stock performance, with quantitative estimates if possible", "mitigation": "Specific actionable strategies to manage or hedge this risk"}}
                ],
                "recommendation": {{
                    "rating": "Buy / Hold / Neutral / Avoid",
                    "rationale": "4-5 detailed sentences explaining the rating by synthesizing: (1) technical setup and momentum, (2) fundamental strength and recent developments, (3) risk/reward assessment with specific price levels, (4) comparison to sector/market, (5) final conviction statement",
                    "watch_items": ["Specific metric or event to monitor with details", "Specific metric or event to monitor with details", "Specific metric or event to monitor with details", "Specific metric or event to monitor with details"],
                    "potential_action": "Detailed action steps with specific entry/exit prices, position sizing guidance, and timeframe (e.g., 'Initiate 2-3% position on pullback to $X-$Y support zone, add on breakout above $Z', 'Hold current position through Q4 earnings, trim 25% if guidance disappoints')"
                }},
                "bottom_line": "Comprehensive 2-3 sentence final takeaway that synthesizes the entire analysis into a clear investment thesis, including key conviction points and critical watch items"
            }}
            
            Focus on:
            - Professional equity research style like institutional reports
            - Specific numbers and metrics from the data provided
            - Realistic assessment - acknowledge data limitations
            - Clear actionable insights
            - Risk-aware perspective
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": """You are a senior equity research analyst at a top-tier investment bank creating comprehensive, institutional-quality stock reports. 
                    
Use web search to find:
- Recent earnings reports and guidance
- Latest analyst upgrades/downgrades with price targets
- Breaking news and market-moving events
- Industry trends and competitive developments
- Recent management commentary and strategic initiatives

Provide DETAILED, COMPREHENSIVE analysis with:
- Specific numbers, percentages, and metrics
- Clear explanations of trends and their implications
- Multiple catalysts and risks with thorough rationale
- Actionable insights for investment decisions
- Professional language matching institutional research quality

IMPORTANT: Your response MUST be valid JSON only, with no additional text before or after the JSON object."""},
                    {"role": "user", "content": analysis_prompt}
                ],
                web_search_options={
                    "search_context_size": "high"
                },
                max_completion_tokens=8000
            )
            
            # Parse JSON from response
            response_text = response.choices[0].message.content
            
            if response_text is None:
                raise ValueError("Empty response from API")
            
            # Extract JSON from response if it's wrapped in markdown code blocks
            response_text = response_text.strip()
            if response_text.startswith("```"):
                # Remove markdown code blocks
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            analysis_result = json.loads(response_text)
            return analysis_result
            
        except Exception as e:
            print(f"Error generating GPT analysis: {e}")
            return self._get_fallback_analysis()
    
    def _prepare_data_summary(self, ticker, stock_info, financial_data, options_data, key_metrics):
        """Prepare a comprehensive data summary for GPT analysis"""
        
        summary_parts = []
        
        # Basic stock info
        if stock_info:
            current_price = stock_info.get('currentPrice', 'N/A')
            market_cap = stock_info.get('marketCap', 'N/A')
            pe_ratio = stock_info.get('forwardPE', stock_info.get('trailingPE', 'N/A'))
            pb_ratio = stock_info.get('priceToBook', 'N/A')
            beta = stock_info.get('beta', 'N/A')
            dividend_yield = stock_info.get('dividendYield', 0)
            
            market_cap_str = f"${market_cap/1e6:.1f}M" if market_cap != 'N/A' and market_cap else 'N/A'
            div_yield_str = f"{dividend_yield*100:.2f}%" if dividend_yield else "N/A"
            
            summary_parts.append(f"Stock Info: {ticker} @ ${current_price}, Market Cap={market_cap_str}, P/E={pe_ratio}, P/B={pb_ratio}, Beta={beta}, Div Yield={div_yield_str}")
        
        # Financial highlights from balance sheet and income statement
        if financial_data:
            try:
                # Balance sheet metrics
                if not financial_data['balance_sheet'].empty:
                    bs = financial_data['balance_sheet']
                    latest_bs = bs.iloc[0] if len(bs) > 0 else None
                    
                    if latest_bs is not None:
                        total_assets = latest_bs.get('Total Assets', 'N/A')
                        total_debt = latest_bs.get('Total Debt', latest_bs.get('Long Term Debt', 'N/A'))
                        total_equity = latest_bs.get('Stockholders Equity', latest_bs.get('Total Equity Gross Minority Interest', 'N/A'))
                        cash = latest_bs.get('Cash And Cash Equivalents', 'N/A')
                        
                        # Calculate debt ratios if data available
                        if total_debt != 'N/A' and total_equity != 'N/A' and total_equity != 0:
                            de_ratio = total_debt / total_equity if total_equity else 'N/A'
                        else:
                            de_ratio = 'N/A'
                        
                        if total_debt != 'N/A' and total_assets != 'N/A' and total_assets != 0:
                            da_ratio = total_debt / total_assets if total_assets else 'N/A'
                        else:
                            da_ratio = 'N/A'
                        
                        assets_str = f"${total_assets/1e6:.1f}M" if total_assets != 'N/A' else 'N/A'
                        equity_str = f"${total_equity/1e6:.1f}M" if total_equity != 'N/A' else 'N/A'
                        debt_str = f"${total_debt/1e6:.1f}M" if total_debt != 'N/A' else 'N/A'
                        cash_str = f"${cash/1e6:.1f}M" if cash != 'N/A' else 'N/A'
                        de_str = f"{de_ratio:.2f}" if de_ratio != 'N/A' else 'N/A'
                        da_str = f"{da_ratio:.2f}" if da_ratio != 'N/A' else 'N/A'
                        
                        summary_parts.append(f"Balance Sheet: Assets={assets_str}, Equity={equity_str}, Debt={debt_str}, Cash={cash_str}, D/E={de_str}, D/A={da_str}")
                
                # Income statement metrics
                if not financial_data['income_stmt'].empty:
                    income = financial_data['income_stmt']
                    latest_income = income.iloc[0] if len(income) > 0 else None
                    
                    if latest_income is not None:
                        revenue = latest_income.get('Total Revenue', 'N/A')
                        net_income = latest_income.get('Net Income', 'N/A')
                        operating_income = latest_income.get('Operating Income', 'N/A')
                        gross_profit = latest_income.get('Gross Profit', 'N/A')
                        
                        # Calculate margins if data available
                        if revenue != 'N/A' and revenue != 0:
                            gross_margin = (gross_profit / revenue * 100) if gross_profit != 'N/A' else 'N/A'
                            operating_margin = (operating_income / revenue * 100) if operating_income != 'N/A' else 'N/A'
                            net_margin = (net_income / revenue * 100) if net_income != 'N/A' else 'N/A'
                        else:
                            gross_margin = operating_margin = net_margin = 'N/A'
                        
                        revenue_str = f"${revenue/1e6:.1f}M" if revenue != 'N/A' else 'N/A'
                        income_str = f"${net_income/1e6:.1f}M" if net_income != 'N/A' else 'N/A'
                        gm_str = f"{gross_margin:.1f}%" if gross_margin != 'N/A' else 'N/A'
                        om_str = f"{operating_margin:.1f}%" if operating_margin != 'N/A' else 'N/A'
                        nm_str = f"{net_margin:.1f}%" if net_margin != 'N/A' else 'N/A'
                        
                        summary_parts.append(f"Income Statement: Revenue={revenue_str}, Net Income={income_str}, Gross Margin={gm_str}, Operating Margin={om_str}, Net Margin={nm_str}")
                
                # Cash flow metrics
                if not financial_data['cash_flow'].empty:
                    cf = financial_data['cash_flow']
                    latest_cf = cf.iloc[0] if len(cf) > 0 else None
                    
                    if latest_cf is not None:
                        operating_cf = latest_cf.get('Operating Cash Flow', 'N/A')
                        capex = latest_cf.get('Capital Expenditure', 'N/A')
                        free_cf = latest_cf.get('Free Cash Flow', 'N/A')
                        
                        ocf_str = f"${operating_cf/1e6:.1f}M" if operating_cf != 'N/A' else 'N/A'
                        capex_str = f"${capex/1e6:.1f}M" if capex != 'N/A' else 'N/A'
                        fcf_str = f"${free_cf/1e6:.1f}M" if free_cf != 'N/A' else 'N/A'
                        
                        summary_parts.append(f"Cash Flow: OCF={ocf_str}, CapEx={capex_str}, FCF={fcf_str}")
            except Exception as e:
                print(f"Error processing financial data: {e}")
        
        # Key metrics (volatility, technicals)
        if key_metrics:
            # Volatility metrics
            hist_vol = key_metrics.get('hist_volatility', 'N/A')
            avg_iv_calls = key_metrics.get('avg_iv_calls', 'N/A')
            avg_iv_puts = key_metrics.get('avg_iv_puts', 'N/A')
            
            hist_vol_str = f"{hist_vol:.2f}%" if hist_vol != 'N/A' else 'N/A'
            iv_calls_str = f"{avg_iv_calls:.2f}%" if avg_iv_calls != 'N/A' else 'N/A'
            iv_puts_str = f"{avg_iv_puts:.2f}%" if avg_iv_puts != 'N/A' else 'N/A'
            summary_parts.append(f"Volatility: Historical={hist_vol_str}, Avg IV Calls={iv_calls_str}, Avg IV Puts={iv_puts_str}")
            
            # Technical indicators
            sma_20 = key_metrics.get('sma_20')
            sma_50 = key_metrics.get('sma_50')
            sma_200 = key_metrics.get('sma_200')
            sma_trend = key_metrics.get('sma_trend', 'N/A')
            rsi = key_metrics.get('rsi')
            rsi_signal = key_metrics.get('rsi_signal', 'N/A')
            
            sma_20_str = f"${sma_20:.2f}" if sma_20 is not None else 'N/A'
            sma_50_str = f"${sma_50:.2f}" if sma_50 is not None else 'N/A'
            sma_200_str = f"${sma_200:.2f}" if sma_200 is not None else 'N/A'
            rsi_str = f"{rsi:.1f}" if rsi is not None else 'N/A'
            
            summary_parts.append(f"Technical Indicators: SMA-20={sma_20_str}, SMA-50={sma_50_str}, SMA-200={sma_200_str}, Trend={sma_trend}, RSI={rsi_str} ({rsi_signal})")
            
            # Options sentiment
            pcr = key_metrics.get('put_call_ratio')
            pcr_signal = key_metrics.get('pcr_signal', 'N/A')
            pcr_str = f"{pcr:.2f}" if pcr is not None else 'N/A'
            summary_parts.append(f"Options Sentiment: Put/Call Ratio={pcr_str} ({pcr_signal})")
        
        # Options activity
        if options_data:
            calls_count = len(options_data['calls']) if not options_data['calls'].empty else 0
            puts_count = len(options_data['puts']) if not options_data['puts'].empty else 0
            
            # Calculate Put/Call ratio by volume if available
            if calls_count > 0 and puts_count > 0:
                try:
                    total_call_volume = options_data['calls']['volume'].sum()
                    total_put_volume = options_data['puts']['volume'].sum()
                    pcr = total_put_volume / total_call_volume if total_call_volume > 0 else 'N/A'
                    pcr_str = f"{pcr:.2f}" if pcr != 'N/A' else 'N/A'
                    summary_parts.append(f"Options Activity: {calls_count} calls, {puts_count} puts, PCR={pcr_str}")
                except:
                    summary_parts.append(f"Options Activity: {calls_count} calls, {puts_count} puts")
        
        return " | ".join(summary_parts) if summary_parts else f"Limited data available for {ticker}"
    
    def _get_fallback_analysis(self):
        """Return fallback analysis if GPT call fails"""
        return {
            "executive_summary": "Analysis unavailable due to API limitations. Please review the financial data and metrics manually.",
            "quick_facts": {
                "debt_to_equity": "Data unavailable",
                "debt_to_assets": "Data unavailable",
                "net_debt": "Data unavailable",
                "total_assets": "Data unavailable",
                "total_equity": "Data unavailable",
                "cash_position": "Data unavailable",
                "technical_trend": "Data unavailable",
                "options_sentiment": "Data unavailable",
                "valuation_metrics": "Data unavailable"
            },
            "financial_health": {
                "leverage": {"metric": "N/A", "trend": "N/A", "interpretation": "Data unavailable"},
                "liquidity": {"metric": "N/A", "trend": "N/A", "interpretation": "Data unavailable"},
                "profitability": {"metric": "N/A", "trend": "N/A", "interpretation": "Data unavailable"},
                "cash_flow": {"metric": "N/A", "trend": "N/A", "interpretation": "Data unavailable"}
            },
            "technical_options_landscape": "Technical and options analysis unavailable. Please review charts and options data manually.",
            "catalysts": [
                {"catalyst": "Data unavailable", "why_matters": "API limitations", "timing": "N/A"}
            ],
            "risks": [
                {"risk": "Data unavailable", "impact": "API limitations", "mitigation": "Manual review required"}
            ],
            "recommendation": {
                "rating": "Neutral",
                "rationale": "Analysis unavailable due to API limitations. Manual review recommended.",
                "watch_items": ["Check financial statements", "Review technical charts", "Monitor news"],
                "potential_action": "Conduct manual analysis before making investment decisions"
            },
            "bottom_line": "Automated analysis unavailable. Please review all data manually before making investment decisions."
        }
