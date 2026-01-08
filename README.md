# Fund Data Chatbot

A sophisticated chatbot that analyzes fund trades and holdings data from CSV files. The chatbot can answer questions about fund performance, total trades/holdings, and provide detailed analysis without relying on external internet sources.

## Features

- **Fund Analysis**: Analyze trades and holdings for specific funds
- **Performance Metrics**: Get P&L data (Daily, Monthly, Quarterly, Year-to-Date)
- **Top Performers**: Identify best performing funds
- **Data Validation**: Only answers questions based on provided data files
- **User-Friendly Interface**: Modern web interface with suggested questions
- **Error Handling**: Graceful responses when data is not available

## Data Files

The chatbot uses two CSV files:

1. **trades.csv**: Contains trade execution data with columns including:
   - PortfolioName, TradeTypeName, SecurityId, Quantity, Price, Principal, etc.

2. **holdings.csv**: Contains portfolio holdings data with columns including:
   - PortfolioName, SecName, MV_Base, PL_DTD, PL_MTD, PL_QTD, PL_YTD, etc.

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the application:
   ```bash
   python app.py
   ```

3. Open your browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

## Usage Examples

### Basic Questions

- **Total Trades**: "What are the total number of trades for HoldCo 1?"
- **Total Holdings**: "How many holdings does Heather fund have?"
- **Fund Performance**: "What is the P&L for Garfield fund?"
- **Top Performers**: "Which funds performed better this year?"
- **Available Funds**: "List all available funds"

### Advanced Questions

- **Holdings Summary**: "Show me the holdings summary for Garfield fund"
- **Search Funds**: "Find funds with 'Investment' in the name"
- **Period-specific P&L**: "What is the quarterly P&L for all funds?"

### Sample Questions You Can Ask

1. "Total number of trades for HoldCo 1"
2. "Which funds performed better depending on the yearly Profit and Loss?"
3. "Show holdings summary for Heather fund"
4. "What is the daily P&L for all funds?"
5. "List top 5 performing funds this year"
6. "How many total holdings are there across all funds?"

## Response Format

- **Successful queries**: Detailed responses with formatted numbers and clear explanations
- **Data not found**: "Sorry, cannot find the answer" (does not search the internet)
- **Invalid questions**: Helpful suggestions for valid question types

## Technical Details

### Architecture

- **Backend**: Flask web framework with Python
- **Data Processing**: Pandas for CSV data analysis
- **Frontend**: HTML/CSS/JavaScript with modern UI
- **Chatbot Logic**: Natural language processing for fund-related queries

### Key Components

1. **FundDataAnalyzer**: Core data analysis engine
2. **FundChatbot**: Natural language processing and response generation
3. **Flask App**: Web interface and API endpoints
4. **Templates**: Modern, responsive web interface

### Error Handling

The chatbot handles various error scenarios:
- Missing data files
- Invalid fund names
- Unsupported question types
- Data parsing errors

## Data Privacy

- All processing is done locally
- No data is sent to external services
- No internet queries for missing data
- Secure local processing only

## Troubleshooting

### Common Issues

1. **Port already in use**: Change the port in `app.py` or stop other services
2. **Missing dependencies**: Run `pip install -r requirements.txt` again
3. **File not found**: Ensure trades.csv and holdings.csv are in the same directory

### Data Format Issues

- Ensure CSV files are properly formatted
- Check that required columns exist (PortfolioName, etc.)
- Verify date formats are consistent

## Future Enhancements

- Export results to CSV/Excel
- Advanced filtering and search
- Historical trend analysis
- Custom report generation
- Multi-language support

## Support

For issues or questions, please check the error logs in the terminal or contact support.