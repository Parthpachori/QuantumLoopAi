import pandas as pd
import numpy as np
from datetime import datetime
import re

class FundDataAnalyzer:
    def __init__(self, trades_file, holdings_file):
        """Initialize the analyzer with trades and holdings data"""
        self.trades_df = pd.read_csv(trades_file)
        self.holdings_df = pd.read_csv(holdings_file)
        
        # Clean and preprocess data
        self._clean_data()
        
    def _clean_data(self):
        """Clean and standardize the data"""
        # Convert date columns to datetime
        date_columns = ['TradeDate', 'SettleDate', 'AsOfDate', 'OpenDate', 'CloseDate']
        for col in date_columns:
            if col in self.trades_df.columns:
                self.trades_df[col] = pd.to_datetime(self.trades_df[col], errors='coerce')
            if col in self.holdings_df.columns:
                self.holdings_df[col] = pd.to_datetime(self.holdings_df[col], errors='coerce')
        
        # Standardize fund names
        if 'PortfolioName' in self.trades_df.columns:
            self.trades_df['PortfolioName'] = self.trades_df['PortfolioName'].str.strip()
        if 'PortfolioName' in self.holdings_df.columns:
            self.holdings_df['PortfolioName'] = self.holdings_df['PortfolioName'].str.strip()
    
    def get_total_trades(self, fund_name=None):
        """Get total number of trades for a specific fund or all funds"""
        if fund_name:
            fund_trades = self.trades_df[self.trades_df['PortfolioName'].str.contains(fund_name, case=False, na=False)]
            return len(fund_trades)
        else:
            return len(self.trades_df)
    
    def get_total_holdings(self, fund_name=None):
        """Get total number of holdings for a specific fund or all funds"""
        if fund_name:
            fund_holdings = self.holdings_df[self.holdings_df['PortfolioName'].str.contains(fund_name, case=False, na=False)]
            return len(fund_holdings)
        else:
            return len(self.holdings_df)
    
    def get_fund_performance(self, fund_name=None):
        """Get fund performance based on P&L data"""
        if fund_name:
            fund_holdings = self.holdings_df[self.holdings_df['PortfolioName'].str.contains(fund_name, case=False, na=False)]
        else:
            fund_holdings = self.holdings_df
        
        if fund_holdings.empty:
            return None
        
        # Calculate total P&L for different periods
        performance = {
            'total_pl_dtd': fund_holdings['PL_DTD'].sum(),
            'total_pl_qtd': fund_holdings['PL_QTD'].sum(),
            'total_pl_mtd': fund_holdings['PL_MTD'].sum(),
            'total_pl_ytd': fund_holdings['PL_YTD'].sum(),
            'fund_count': fund_holdings['PortfolioName'].nunique()
        }
        
        return performance
    
    def get_top_performing_funds(self, period='YTD', top_n=5):
        """Get top performing funds based on P&L for a specific period"""
        pl_column = f'PL_{period.upper()}'
        
        if pl_column not in self.holdings_df.columns:
            return None
        
        fund_performance = self.holdings_df.groupby('PortfolioName')[pl_column].sum().sort_values(ascending=False)
        
        return fund_performance.head(top_n).to_dict()
    
    def get_fund_holdings_summary(self, fund_name):
        """Get detailed holdings summary for a specific fund"""
        fund_holdings = self.holdings_df[self.holdings_df['PortfolioName'].str.contains(fund_name, case=False, na=False)]
        
        if fund_holdings.empty:
            return None
        
        summary = {
            'total_holdings': len(fund_holdings),
            'total_market_value': fund_holdings['MV_Base'].sum(),
            'total_pl_ytd': fund_holdings['PL_YTD'].sum(),
            'unique_securities': fund_holdings['SecName'].nunique(),
            'top_holdings': fund_holdings.nlargest(5, 'MV_Base')[['SecName', 'MV_Base', 'PL_YTD']].to_dict('records')
        }
        
        return summary
    
    def search_funds_by_name(self, search_term):
        """Search for funds containing the search term"""
        trades_funds = self.trades_df[self.trades_df['PortfolioName'].str.contains(search_term, case=False, na=False)]['PortfolioName'].unique()
        holdings_funds = self.holdings_df[self.holdings_df['PortfolioName'].str.contains(search_term, case=False, na=False)]['PortfolioName'].unique()
        
        all_funds = set(list(trades_funds) + list(holdings_funds))
        return list(all_funds)
    
    def get_available_funds(self):
        """Get list of all available funds"""
        trades_funds = self.trades_df['PortfolioName'].unique()
        holdings_funds = self.holdings_df['PortfolioName'].unique()
        
        all_funds = set(list(trades_funds) + list(holdings_funds))
        return sorted([fund for fund in all_funds if pd.notna(fund)])

class FundChatbot:
    def __init__(self, analyzer):
        """Initialize the chatbot with the data analyzer"""
        self.analyzer = analyzer
        
    def process_question(self, question):
        """Process user question and return appropriate response"""
        question_lower = question.lower().strip()
        
        try:
            # Question: Total number of trades for a fund
            if any(word in question_lower for word in ['total trades', 'number of trades', 'trades for']):
                fund_name = self._extract_fund_name(question)
                total_trades = self.analyzer.get_total_trades(fund_name)
                
                if fund_name:
                    return f"Total number of trades for '{fund_name}': {total_trades}"
                else:
                    return f"Total number of trades across all funds: {total_trades}"
            
            # Question: Total number of holdings for a fund
            elif any(word in question_lower for word in ['total holdings', 'number of holdings', 'holdings for']):
                fund_name = self._extract_fund_name(question)
                total_holdings = self.analyzer.get_total_holdings(fund_name)
                
                if fund_name:
                    return f"Total number of holdings for '{fund_name}': {total_holdings}"
                else:
                    return f"Total number of holdings across all funds: {total_holdings}"
            
            # Question: Fund performance / P&L
            elif any(word in question_lower for word in ['performance', 'profit', 'loss', 'p&l', 'pl']):
                fund_name = self._extract_fund_name(question)
                performance = self.analyzer.get_fund_performance(fund_name)
                
                if performance is None:
                    return f"Sorry, cannot find performance data for '{fund_name}'"
                
                if fund_name:
                    return f"Performance for '{fund_name}':\n" + \
                           f"Daily P&L: ${performance['total_pl_dtd']:,.2f}\n" + \
                           f"Monthly P&L: ${performance['total_pl_mtd']:,.2f}\n" + \
                           f"Quarterly P&L: ${performance['total_pl_qtd']:,.2f}\n" + \
                           f"Year-to-Date P&L: ${performance['total_pl_ytd']:,.2f}"
                else:
                    return f"Overall performance across all funds:\n" + \
                           f"Daily P&L: ${performance['total_pl_dtd']:,.2f}\n" + \
                           f"Monthly P&L: ${performance['total_pl_mtd']:,.2f}\n" + \
                           f"Quarterly P&L: ${performance['total_pl_qtd']:,.2f}\n" + \
                           f"Year-to-Date P&L: ${performance['total_pl_ytd']:,.2f}"
            
            # Question: Top performing funds
            elif any(word in question_lower for word in ['top performing', 'best performing', 'which funds performed']):
                period = self._extract_period(question)
                top_funds = self.analyzer.get_top_performing_funds(period)
                
                if top_funds is None:
                    return "Sorry, cannot find performance data for the specified period"
                
                response = f"Top 5 performing funds ({period}):\n"
                for i, (fund, pl) in enumerate(top_funds.items(), 1):
                    response += f"{i}. {fund}: ${pl:,.2f}\n"
                
                return response.strip()
            
            # Question: Available funds
            elif any(word in question_lower for word in ['available funds', 'list funds', 'which funds']):
                available_funds = self.analyzer.get_available_funds()
                return f"Available funds ({len(available_funds)}):\n" + "\n".join(available_funds)
            
            # Question: Search for specific fund
            elif any(word in question_lower for word in ['search', 'find fund']):
                search_term = question.replace('search', '').replace('find fund', '').strip()
                matching_funds = self.analyzer.search_funds_by_name(search_term)
                
                if matching_funds:
                    return f"Funds matching '{search_term}':\n" + "\n".join(matching_funds)
                else:
                    return f"No funds found matching '{search_term}'"
            
            # Question: Holdings summary for a fund
            elif any(word in question_lower for word in ['holdings summary', 'portfolio summary', 'details for']):
                fund_name = self._extract_fund_name(question)
                summary = self.analyzer.get_fund_holdings_summary(fund_name)
                
                if summary is None:
                    return f"Sorry, cannot find holdings data for '{fund_name}'"
                
                response = f"Holdings summary for '{fund_name}':\n" + \
                          f"Total holdings: {summary['total_holdings']}\n" + \
                          f"Total market value: ${summary['total_market_value']:,.2f}\n" + \
                          f"YTD P&L: ${summary['total_pl_ytd']:,.2f}\n" + \
                          f"Unique securities: {summary['unique_securities']}\n\n" + \
                          f"Top 5 holdings by market value:\n"
                
                for i, holding in enumerate(summary['top_holdings'], 1):
                    response += f"{i}. {holding['SecName']}: ${holding['MV_Base']:,.2f} (P&L: ${holding['PL_YTD']:,.2f})\n"
                
                return response.strip()
            
            else:
                return "Sorry, I don't understand that question. Try asking about:\n" + \
                       "- Total trades/holdings for a fund\n" + \
                       "- Fund performance (P&L)\n" + \
                       "- Top performing funds\n" + \
                       "- Available funds\n" + \
                       "- Holdings summary for a fund"
                
        except Exception as e:
            return f"Sorry, an error occurred while processing your question: {str(e)}"
    
    def _extract_fund_name(self, question):
        """Extract fund name from question"""
        # Look for quoted fund names first
        quoted_match = re.search(r'"([^"]*)"', question)
        if quoted_match:
            return quoted_match.group(1)
        
        # Look for common fund name patterns
        words = question.split()
        fund_keywords = ['fund', 'portfolio', 'holdco', 'client', 'trust', 'investment']
        
        for i, word in enumerate(words):
            if any(keyword in word.lower() for keyword in fund_keywords):
                # Try to capture the fund name (this word and possibly the next few)
                if i < len(words) - 1:
                    # Look for multi-word fund names
                    fund_name = words[i]
                    for j in range(i+1, min(i+3, len(words))):
                        if not any(char in words[j] for char in ['?', '.', ',', '!']):
                            fund_name += ' ' + words[j]
                        else:
                            break
                    return fund_name.strip()
                else:
                    return word
        
        # If no specific fund name found, return None
        return None
    
    def _extract_period(self, question):
        """Extract time period from question"""
        question_lower = question.lower()
        
        if 'daily' in question_lower or 'dtd' in question_lower:
            return 'DTD'
        elif 'monthly' in question_lower or 'mtd' in question_lower:
            return 'MTD'
        elif 'quarterly' in question_lower or 'qtd' in question_lower:
            return 'QTD'
        elif 'yearly' in question_lower or 'ytd' in question_lower:
            return 'YTD'
        else:
            return 'YTD'  # Default to YTD