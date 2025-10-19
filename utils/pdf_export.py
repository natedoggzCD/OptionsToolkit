from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import plotly.io as pio
import os
import tempfile

class PDFExporter:
    """Handles PDF export functionality for analysis reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f77b4'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2ca02c'),
            spaceAfter=12,
            spaceBefore=12
        )
    
    def export_analysis_report(self, ticker, stock_info, financial_data, analysis_data, gpt_analysis, output_path):
        """Export comprehensive analysis report to PDF"""
        
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        
        # Title
        title = Paragraph(f"Stock Analysis Report: {ticker}", self.title_style)
        story.append(title)
        
        date_str = datetime.now().strftime("%B %d, %Y %I:%M %p")
        date_para = Paragraph(f"<i>Generated on {date_str}</i>", self.styles['Normal'])
        story.append(date_para)
        story.append(Spacer(1, 0.3*inch))
        
        # AI Summary Section
        if gpt_analysis:
            story.append(Paragraph("AI-Powered Analysis Summary", self.heading_style))
            
            sections = [
                ('Stock Outlook', gpt_analysis.get('stock_outlook', 'N/A')),
                ('Financial Health', gpt_analysis.get('financial_health', 'N/A')),
                ('Market Sentiment', gpt_analysis.get('sentiment_analysis', 'N/A')),
                ('Market Position', gpt_analysis.get('market_positioning', 'N/A')),
                ('Volatility Analysis', gpt_analysis.get('volatility_analysis', 'N/A'))
            ]
            
            for section_title, content in sections:
                story.append(Paragraph(f"<b>{section_title}:</b>", self.styles['Normal']))
                story.append(Paragraph(content, self.styles['Normal']))
                story.append(Spacer(1, 0.15*inch))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Stock Information
        story.append(Paragraph("Stock Information", self.heading_style))
        
        if stock_info:
            info_data = [
                ['Metric', 'Value'],
                ['Current Price', f"${stock_info.get('currentPrice', 'N/A')}"],
                ['Market Cap', f"${stock_info.get('marketCap', 0):,.0f}" if stock_info.get('marketCap') else 'N/A'],
                ['P/E Ratio', f"{stock_info.get('forwardPE', 'N/A')}"],
                ['52W High', f"${stock_info.get('fiftyTwoWeekHigh', 'N/A')}"],
                ['52W Low', f"${stock_info.get('fiftyTwoWeekLow', 'N/A')}"],
                ['Beta', f"{stock_info.get('beta', 'N/A')}"],
                ['Volume', f"{stock_info.get('volume', 0):,}"]
            ]
            
            info_table = Table(info_data, colWidths=[3*inch, 3*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(info_table)
        
        story.append(Spacer(1, 0.3*inch))
        
        # Volatility Metrics
        if 'key_metrics' in analysis_data and analysis_data['key_metrics']:
            story.append(Paragraph("Volatility Metrics", self.heading_style))
            
            metrics = analysis_data['key_metrics']
            vol_data = [
                ['Metric', 'Value'],
                ['Historical Volatility (30d)', f"{metrics.get('hist_volatility', 0):.2f}%"],
                ['Avg IV (Calls)', f"{metrics.get('avg_iv_calls', 0):.2f}%"],
                ['Avg IV (Puts)', f"{metrics.get('avg_iv_puts', 0):.2f}%"]
            ]
            
            vol_table = Table(vol_data, colWidths=[3*inch, 3*inch])
            vol_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(vol_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Top Options
        if 'top_options' in analysis_data:
            story.append(Paragraph("Top Nearest Expiring Options", self.heading_style))
            
            # Calls
            if analysis_data['top_options']['calls']:
                story.append(Paragraph("<b>Top 3 Calls:</b>", self.styles['Normal']))
                
                calls_data = [['Strike', 'Price', 'Volume', 'OI', 'IV', 'Expiration']]
                for call in analysis_data['top_options']['calls'][:3]:
                    calls_data.append([
                        f"${call.get('strike', 0):.2f}",
                        f"${call.get('lastPrice', 0):.2f}",
                        f"{call.get('volume', 0):,}",
                        f"{call.get('openInterest', 0):,}",
                        f"{call.get('impliedVolatility', 0)*100:.2f}%",
                        str(call.get('expiration', ''))[:10]
                    ])
                
                calls_table = Table(calls_data, colWidths=[1*inch]*6)
                calls_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(calls_table)
                story.append(Spacer(1, 0.2*inch))
            
            # Puts
            if analysis_data['top_options']['puts']:
                story.append(Paragraph("<b>Top 3 Puts:</b>", self.styles['Normal']))
                
                puts_data = [['Strike', 'Price', 'Volume', 'OI', 'IV', 'Expiration']]
                for put in analysis_data['top_options']['puts'][:3]:
                    puts_data.append([
                        f"${put.get('strike', 0):.2f}",
                        f"${put.get('lastPrice', 0):.2f}",
                        f"{put.get('volume', 0):,}",
                        f"{put.get('openInterest', 0):,}",
                        f"{put.get('impliedVolatility', 0)*100:.2f}%",
                        str(put.get('expiration', ''))[:10]
                    ])
                
                puts_table = Table(puts_data, colWidths=[1*inch]*6)
                puts_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.red),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightpink),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(puts_table)
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def export_chart_to_image(self, fig, filename):
        """Export plotly figure to image file"""
        try:
            temp_dir = tempfile.gettempdir()
            img_path = os.path.join(temp_dir, filename)
            pio.write_image(fig, img_path, format='png', width=800, height=600)
            return img_path
        except Exception as e:
            print(f"Error exporting chart: {e}")
            return None
