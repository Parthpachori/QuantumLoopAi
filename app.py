from flask import Flask, render_template, request, jsonify
from fund_chatbot import FundDataAnalyzer, FundChatbot
import os

app = Flask(__name__)

# Initialize the analyzer and chatbot
try:
    analyzer = FundDataAnalyzer('trades.csv', 'holdings.csv')
    chatbot = FundChatbot(analyzer)
    initialization_success = True
except Exception as e:
    initialization_success = False
    initialization_error = str(e)

@app.route('/')
def index():
    """Render the main chatbot interface"""
    if initialization_success:
        available_funds = analyzer.get_available_funds()
        return render_template('index.html', available_funds=available_funds)
    else:
        return render_template('error.html', error=initialization_error)

@app.route('/ask', methods=['POST'])
def ask_question():
    """Handle chatbot questions"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({'response': 'Please enter a question.', 'error': True})
        
        # Process the question
        response = chatbot.process_question(question)
        
        return jsonify({
            'response': response,
            'error': False
        })
    
    except Exception as e:
        return jsonify({
            'response': f'Sorry, an error occurred: {str(e)}',
            'error': True
        })

@app.route('/get_funds')
def get_funds():
    """Get list of available funds"""
    try:
        if initialization_success:
            funds = analyzer.get_available_funds()
            return jsonify({'funds': funds, 'error': False})
        else:
            return jsonify({'funds': [], 'error': True, 'message': 'Failed to initialize data'})
    except Exception as e:
        return jsonify({'funds': [], 'error': True, 'message': str(e)})

@app.route('/suggested_questions')
def get_suggested_questions():
    """Get suggested questions for the user"""
    suggested = [
        "What are the total number of trades for HoldCo 1?",
        "Which funds performed better this year?",
        "Show me the holdings summary for Garfield fund",
        "What is the total P&L for all funds?",
        "List all available funds",
        "How many holdings does Heather fund have?"
    ]
    return jsonify({'questions': suggested})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)