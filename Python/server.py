"""
Hybrid EA Python Backend Server
Purpose: Bridge between MT5 and AI (Ollama)
Features:
  - Receive technical data from MT5
  - Fetch news sentiment and option data
  - Send to Ollama AI for analysis
  - Return trading signals
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import logging
from datetime import datetime
import threading
import time
import os

# Import custom modules
from data_fetcher import NewsFetcher, OptionDataFetcher
from ollama_integration import OllamaAnalyzer
from signal_processor import SignalProcessor
from config import CONFIG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../Logs/server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize components
news_fetcher = NewsFetcher()
option_fetcher = OptionDataFetcher()
ollama_analyzer = OllamaAnalyzer()
signal_processor = SignalProcessor()

# Global state for memory management
last_analysis_data = {}
last_signal_data = {}
analysis_lock = threading.Lock()
price_memory = {}  # Store historical data per symbol for AI context
parameters = {
    'min_confidence': 70,
    'stop_loss': 20,
    'take_profit': 40,
    'lot_size': 0.1
}


class PriceMemory:
    """Manage price history for AI context"""
    def __init__(self):
        self.history = []
        self.max_size = 200  # Store up to 200 candles (~8 days on H1)
    
    def initialize(self, history_data):
        """Initialize with 200-candle history"""
        self.history = history_data if history_data else []
        logger.info(f"Price memory initialized with {len(self.history)} candles (~{len(self.history)/24:.1f} days on H1)")
    
    def add_candle(self, ohlc):
        """Add new candle and maintain max size"""
        self.history.insert(0, ohlc)  # Add to front (newest first)
        if len(self.history) > self.max_size:
            self.history = self.history[:self.max_size]  # Keep latest 200
    
    def get_summary(self):
        """Get summary of stored price history"""
        if not self.history:
            return "No price history in memory"
        
        highs = [h.get('h', 0) for h in self.history]
        lows = [l.get('l', 0) for l in self.history]
        
        return f"Memory has {len(self.history)} candles (~{len(self.history)/24:.1f} days): High={max(highs):.2f}, Low={min(lows):.2f}"



@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0'
    }), 200


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Main API endpoint to receive MT5 data and return trading signal
    On first call (init=true): stores 50-candle history
    On updates (init=false): uses stored history + new candle for analysis
    """
    global price_memory, last_signal_data, last_analysis_data
    
    try:
        # Get data from MT5
        mt5_data = request.get_json()
        
        if not mt5_data:
            return jsonify({'error': 'No data provided'}), 400
        
        symbol = mt5_data.get('symbol', 'UNKNOWN')
        is_init = mt5_data.get('init', False)
        
        logger.info(f"Received MT5 data for {symbol} (init={is_init})")
        
        # Manage price memory
        if symbol not in price_memory:
            price_memory[symbol] = PriceMemory()
        
        # Handle initialization
        if is_init:
            # First time: store history
            history = mt5_data.get('history', [])
            price_memory[symbol].initialize(history)
            logger.info(f"[INIT] Initialized AI memory for {symbol}")
        else:
            # Update: add new candle to memory
            current_ohlc = {
                'o': mt5_data['ohlc'].get('open', 0),
                'h': mt5_data['ohlc'].get('high', 0),
                'l': mt5_data['ohlc'].get('low', 0),
                'c': mt5_data['ohlc'].get('close', 0)
            }
            price_memory[symbol].add_candle(current_ohlc)
            logger.info(f"[UPDATE] {price_memory[symbol].get_summary()}")
        
        # Store data globally (for debugging/logging)
        with analysis_lock:
            last_analysis_data = mt5_data.copy()
        
        # Fetch external data
        news_data = news_fetcher.fetch_sentiment(mt5_data['symbol'])
        option_data = option_fetcher.fetch_option_data(mt5_data['symbol'])
        
        logger.info(f"News sentiment: {news_data.get('sentiment')}")
        logger.info(f"Option Put/Call ratio: {option_data.get('put_call_ratio')}")
        
        # Prepare combined analysis data with AI memory
        analysis_payload = {
            'technical': {
                'price': mt5_data['price']['bid'],
                'ohlc': mt5_data['ohlc'],
                'history': price_memory[symbol].history,  # Use stored memory
                'murray_math': mt5_data['murray_math'],
                'pivot': mt5_data['pivot'],
                'indicators': mt5_data['indicators']
            },
            'sentiment': news_data,
            'options': option_data,
            'timestamp': mt5_data['timestamp']
        }
        
        # Send to Ollama AI for analysis
        ai_decision = ollama_analyzer.analyze(analysis_payload)
        
        logger.info(f"AI Decision: {ai_decision}")
        
        # Process signal to generate trading command
        trading_signal = signal_processor.process(ai_decision, analysis_payload)
        
        logger.info(f"Trading Signal: {trading_signal}")
        
        # Store for dashboard
        with analysis_lock:
            last_signal_data = {
                'action': trading_signal.get('action'),
                'confidence': trading_signal.get('confidence'),
                'bias': trading_signal.get('bias'),
                'price': mt5_data['price']['bid'],
                'risk_reward_ratio': trading_signal.get('risk_reward_ratio')
            }
            last_analysis_data = {
                'current_price': mt5_data['price']['bid'],
                'bid': mt5_data['price']['bid'],
                'ask': mt5_data['price']['ask'],
                'pivot': mt5_data['pivot']['pivot'],
                'support1': mt5_data['pivot']['support1'],
                'resistance1': mt5_data['pivot']['resistance1'],
                'rsi14': mt5_data['indicators']['rsi14'],
                'macd_main': mt5_data['indicators']['macd_main']
            }
        
        # Return to MT5
        return jsonify(trading_signal), 200
        
    except Exception as e:
        logger.error(f"Error in analyze endpoint: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/status', methods=['GET'])
def status():
    """Get analysis status"""
    with analysis_lock:
        return jsonify({
            'last_analysis': last_analysis_data,
            'timestamp': datetime.now().isoformat()
        }), 200


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify({
        'ollama_model': CONFIG['ollama_model'],
        'ollama_url': CONFIG['ollama_url'],
        'news_sources': CONFIG['news_sources'],
        'option_sources': CONFIG['option_sources']
    }), 200


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get recent logs"""
    lines = request.args.get('lines', 50, type=int)
    try:
        with open('../Logs/server.log', 'r') as f:
            log_lines = f.readlines()[-lines:]
        return jsonify({
            'logs': log_lines
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.before_request
def log_request():
    """Log incoming requests"""
    logger.debug(f"{request.method} {request.path}")


@app.after_request
def log_response(response):
    """Log outgoing responses"""
    logger.debug(f"Response: {response.status_code}")
    return response


def periodic_health_check():
    """Periodic health check"""
    while True:
        try:
            # Check Ollama connection
            if not ollama_analyzer.health_check():
                logger.warning("Ollama health check failed")
            
            time.sleep(60)  # Check every minute
        except Exception as e:
            logger.error(f"Health check error: {str(e)}")
            time.sleep(60)


if __name__ == '__main__':
    logger.info("Starting Hybrid EA Backend Server...")
    logger.info(f"Server running at: http://localhost:{CONFIG['server_port']}")
    logger.info(f"API Endpoint: POST {CONFIG['server_host']}:{CONFIG['server_port']}/api/analyze")
    
    # Start health check thread
    health_thread = threading.Thread(target=periodic_health_check, daemon=True)
    health_thread.start()
    
    # Run Flask server (lightweight, no dashboard)
    app.run(
        host=CONFIG['server_host'],
        port=CONFIG['server_port'],
        debug=CONFIG['debug_mode'],
        threaded=True
    )
