# Advanced Configuration Examples

นี่คือการตั้งค่า advanced สำหรับผู้ใช้ที่ต้องการ customization

## 1. Strategy-Specific Configurations

### Conservative Trading (Low Risk)
```python
# ใน config.py
CONFIG['trading'] = {
    'default_position_size': 0.01,  # ลดขนาด
    'min_confidence_threshold': 80,  # เพิ่ม confidence
    'risk_per_trade': 0.005,  # ความเสี่ยง 0.5%
    'risk_reward_ratio_minimum': 2.0,  # ต้องได้ 2:1 ขึ้นไป
}

CONFIG['strategy'] = {
    'max_trades_per_day': 2,  # ลดจำนวนการเทรด
    'max_open_positions': 1,  # เปิดแค่ 1 ครั้ง
    'use_trailing_stop': True,  # ปกป้องกำไร
}
```

### Aggressive Trading (High Risk)
```python
CONFIG['trading'] = {
    'default_position_size': 0.5,  # เพิ่มขนาด
    'min_confidence_threshold': 50,  # ลด threshold
    'risk_per_trade': 0.02,  # ความเสี่ยง 2%
    'risk_reward_ratio_minimum': 0.5,  # อนุญาต RR ต่ำ
}

CONFIG['strategy'] = {
    'max_trades_per_day': 10,
    'max_open_positions': 5,
    'use_trailing_stop': False,
}
```

### Scalping Strategy (Short-term)
```python
CONFIG['trading'] = {
    'default_position_size': 0.1,
    'min_confidence_threshold': 45,
    'risk_reward_ratio_minimum': 0.3,  # ยอมรับ RR ต่ำ
}

CONFIG['strategy'] = {
    'trading_session': 'London',  # Peak volume session
    'max_trades_per_day': 20,
    'max_open_positions': 3,
}

CONFIG['technical'] = {
    'rsi_period': 7,  # ใช้ RSI สั้นลง
    'macd_fast': 5,
    'macd_slow': 13,
}
```

## 2. Multi-Model Strategy

### ใช้หลายๆ Model เพื่อ Consensus
```python
# ใน server.py (modify analyze endpoint)
from ollama_integration import OllamaAnalyzer

def get_consensus_analysis(analysis_data):
    """Get analysis from multiple models and find consensus"""
    models = ['mistral', 'neural-chat', 'dolphin-mixtral']
    results = []
    
    for model in models:
        analyzer = OllamaAnalyzer(model=model)
        result = analyzer.analyze(analysis_data)
        results.append(result)
    
    # Find consensus
    consensus_action = majority_vote([r['action'] for r in results])
    consensus_confidence = average([r['confidence'] for r in results])
    
    return {
        'action': consensus_action,
        'confidence': consensus_confidence,
        'votes': results
    }
```

## 3. Custom News Sources Integration

### เพิ่ม NewsAPI Integration
```python
# ใน data_fetcher.py

import os
from newsapi import NewsApiClient

class NewsAPIFetcher(NewsFetcher):
    def __init__(self, api_key=None):
        super().__init__()
        self.newsapi = NewsApiClient(api_key=api_key or os.getenv('NEWS_API_KEY'))
    
    def fetch_sentiment(self, symbol):
        # Determine forex pair name
        keywords = self._symbol_to_keywords(symbol)
        
        # Fetch from NewsAPI
        articles = self.newsapi.get_everything(
            q=keywords,
            language='en',
            sort_by='publishedAt'
        )
        
        # Analyze sentiment using TextBlob or vader
        sentiment_scores = []
        for article in articles['articles'][:10]:
            title_sentiment = analyze_sentiment(article['title'])
            sentiment_scores.append(title_sentiment)
        
        average_sentiment = sum(sentiment_scores) / len(sentiment_scores)
        
        return {
            'sentiment': 'BULLISH' if average_sentiment > 0.1 else 'BEARISH' if average_sentiment < -0.1 else 'NEUTRAL',
            'score': average_sentiment,
            'article_count': len(articles['articles']),
            'events': [a['title'] for a in articles['articles'][:5]]
        }
    
    def _symbol_to_keywords(self, symbol):
        mapping = {
            'EURUSD': 'EUR USD euro',
            'GBPUSD': 'GBP USD pound',
            'BTCUSD': 'bitcoin BTC cryptocurrency',
        }
        return mapping.get(symbol, symbol)
```

## 4. Notification & Alert System

### ส่ง Signal ไปยัง Telegram
```python
# ใน signal_processor.py

import requests
from config import CONFIG

def send_telegram_notification(signal):
    """Send trading signal to Telegram"""
    if not CONFIG['notifications']['telegram']['enabled']:
        return
    
    token = CONFIG['notifications']['telegram']['bot_token']
    chat_id = CONFIG['notifications']['telegram']['chat_id']
    
    message = f"""
🚨 Hybrid EA Trading Signal

Action: {signal['action']}
Entry: {signal['entry']}
Stop Loss: {signal['stop_loss']}
Take Profit: {signal['take_profit']}
Confidence: {signal['confidence']}%
RR Ratio: {signal['risk_reward_ratio']}

Reasoning: {signal['reasoning'][:200]}...
    """.strip()
    
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        requests.post(url, data=data, timeout=5)
    except Exception as e:
        logger.error(f"Failed to send Telegram notification: {str(e)}")
```

### ส่ง Discord Webhook
```python
def send_discord_notification(signal):
    """Send trading signal to Discord"""
    if not CONFIG['notifications']['discord']['enabled']:
        return
    
    webhook_url = CONFIG['notifications']['discord']['webhook_url']
    
    embed = {
        "title": f"🚨 {signal['action']} Signal",
        "color": 3066993 if signal['action'] == 'BUY' else 15158332,  # Green/Red
        "fields": [
            {"name": "Entry", "value": f"{signal['entry']}", "inline": True},
            {"name": "Stop Loss", "value": f"{signal['stop_loss']}", "inline": True},
            {"name": "Take Profit", "value": f"{signal['take_profit']}", "inline": True},
            {"name": "Confidence", "value": f"{signal['confidence']}%", "inline": True},
            {"name": "R:R Ratio", "value": f"{signal['risk_reward_ratio']}", "inline": True},
            {"name": "Reasoning", "value": signal['reasoning'][:200], "inline": False}
        ]
    }
    
    data = {'embeds': [embed]}
    
    try:
        requests.post(webhook_url, json=data, timeout=5)
    except Exception as e:
        logger.error(f"Failed to send Discord notification: {str(e)}")
```

## 5. Historical Data Logging

### บันทึกข้อมูลสำหรับ Backtesting
```python
# ใน server.py

import sqlite3
from datetime import datetime

class HistoricalDataLogger:
    def __init__(self, db_path='../Logs/trading_history.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY,
                timestamp TEXT,
                symbol TEXT,
                action TEXT,
                entry REAL,
                stop_loss REAL,
                take_profit REAL,
                confidence INT,
                reasoning TEXT
            )
        ''')
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY,
                timestamp TEXT,
                symbol TEXT,
                order_type TEXT,
                entry_price REAL,
                exit_price REAL,
                pnl REAL,
                status TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_signal(self, signal, symbol):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO signals 
            (timestamp, symbol, action, entry, stop_loss, take_profit, confidence, reasoning)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            symbol,
            signal['action'],
            signal['entry'],
            signal['stop_loss'],
            signal['take_profit'],
            signal['confidence'],
            signal['reasoning']
        ))
        
        conn.commit()
        conn.close()
```

## 6. Performance Monitoring

### Dashboard API
```python
# ใน server.py - เพิ่ม endpoint

@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    """Get dashboard stats"""
    try:
        # Get performance stats from logs
        stats = {
            'total_signals': count_signals(),
            'win_rate': calculate_win_rate(),
            'average_rr_ratio': calculate_avg_rr(),
            'daily_pnl': calculate_daily_pnl(),
            'system_health': {
                'ollama': ollama_analyzer.health_check(),
                'uptime': get_uptime()
            }
        }
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

## 7. Risk Management Customization

### Dynamic Position Sizing
```python
# ใน signal_processor.py

def calculate_dynamic_position_size(signal, account_equity, recent_trades):
    """Calculate position size based on recent performance"""
    
    # Calculate win rate from recent trades
    recent_losses = sum(1 for t in recent_trades[-20:] if t['pnl'] < 0)
    recent_wins = len(recent_trades[-20:]) - recent_losses
    
    win_rate = recent_wins / max(len(recent_trades[-20:]), 1)
    
    # Adjust position size based on win rate
    if win_rate > 0.6:
        size_multiplier = 1.5  # Increase size on winning streak
    elif win_rate < 0.4:
        size_multiplier = 0.5  # Decrease size on losing streak
    else:
        size_multiplier = 1.0
    
    base_size = account_equity * 0.01 / signal['stop_loss']
    adjusted_size = base_size * size_multiplier
    
    return min(adjusted_size, account_equity * 0.05)  # Cap at 5% of equity
```

## 8. Machine Learning Integration (Advanced)

### Train Custom Model for Signal Filtering
```python
# ใน signal_processor.py

from sklearn.ensemble import RandomForestClassifier
import numpy as np

class MLSignalFilter:
    def __init__(self, model_path='ml_model.pkl'):
        self.model = RandomForestClassifier(n_estimators=100)
        self.model_path = model_path
    
    def train(self, historical_signals, outcomes):
        """Train model on historical data"""
        # Prepare features
        X = np.array([
            [s['confidence'], s['risk_reward_ratio'], s['bias']]
            for s in historical_signals
        ])
        y = np.array([1 if o['profitable'] else 0 for o in outcomes])
        
        self.model.fit(X, y)
        # Save model
        import pickle
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def predict_signal_quality(self, signal):
        """Predict if signal is likely profitable"""
        features = np.array([[
            signal['confidence'],
            signal['risk_reward_ratio'],
            1 if signal['bias'] == 'BULLISH' else 0
        ]])
        
        probability = self.model.predict_proba(features)[0][1]
        return probability > 0.6  # Only take signals with > 60% prob
```

## 9. Optimization Parameters

### Parameter Optimization Template
```python
# Grid search สำหรับ optimal parameters

from itertools import product

def optimize_parameters():
    param_grid = {
        'rsi_period': [7, 14, 21],
        'min_confidence': [50, 60, 70, 80],
        'position_size': [0.01, 0.05, 0.1, 0.5],
    }
    
    results = []
    for params in product(*param_grid.values()):
        config = dict(zip(param_grid.keys(), params))
        backtest_result = run_backtest(config)
        results.append({
            'params': config,
            'sharpe_ratio': backtest_result['sharpe_ratio'],
            'win_rate': backtest_result['win_rate'],
            'max_drawdown': backtest_result['max_drawdown']
        })
    
    # Find best parameters
    best = max(results, key=lambda x: x['sharpe_ratio'])
    return best['params']
```

---

**หมายเหตุ**: ใช้ features เหล่านี้อย่างระมัดระวัง และทำการ backtest ก่อนใช้งานจริง!
