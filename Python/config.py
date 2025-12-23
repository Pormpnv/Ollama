"""
Configuration Module
Purpose: Centralized configuration for the entire Hybrid EA system
"""

import os
from pathlib import Path

# Get project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# ============================================================================
# SERVER CONFIGURATION
# ============================================================================
CONFIG = {
    # Flask Server
    'server_host': '127.0.0.1',
    'server_port': 5000,
    'debug_mode': False,  # Disable debug mode to prevent auto-reload
    
    # ========================================================================
    # OLLAMA AI CONFIGURATION
    # ========================================================================
    'ollama_url': 'http://localhost:11434',  # Default Ollama local URL
    'ollama_model': 'tinyllama',  # You can use: mistral, neural-chat, llama2, etc.
    # Alternative models: 'mistral', 'neural-chat', 'dolphin-mixtral', 'openchat'
    # Recommendation: Use 'mistral' for balanced performance or 'neural-chat' for trading analysis
    
    # ========================================================================
    # DATA SOURCES
    # ========================================================================
    'news_sources': {
        'forexfactory': {
            'url': 'https://www.forexfactory.com/calendar.php',
            'enabled': True
        },
        'investing': {
            'url': 'https://www.investing.com',
            'enabled': True
        },
        'newsapi': {
            'url': 'https://newsapi.org',
            'api_key': 'YOUR_API_KEY_HERE',  # Get from newsapi.org
            'enabled': False
        }
    },
    
    'option_sources': {
        'coinglass': {
            'url': 'https://www.coinglass.com',
            'enabled': True
        },
        'yahoo_finance': {
            'url': 'https://finance.yahoo.com',
            'enabled': True
        },
        'tradier': {
            'url': 'https://api.tradier.com',
            'api_key': 'YOUR_API_KEY_HERE',
            'enabled': False
        }
    },
    
    # ========================================================================
    # TRADING PARAMETERS
    # ========================================================================
    'trading': {
        'default_position_size': 0.1,  # Default lot size
        'max_position_size': 1.0,
        'min_confidence_threshold': 50,  # Min confidence % to take trade
        'risk_per_trade': 0.01,  # Risk 1% of account per trade
        'risk_reward_ratio_minimum': 1.0,  # Minimum acceptable RR ratio
    },
    
    # ========================================================================
    # TECHNICAL ANALYSIS PARAMETERS
    # ========================================================================
    'technical': {
        'murray_math_period': 20,  # Period for Murray Math calculation
        'rsi_period': 14,
        'rsi_overbought': 70,
        'rsi_oversold': 30,
        'macd_fast': 12,
        'macd_slow': 26,
        'macd_signal': 9,
        'pivot_period': 'daily',  # daily, weekly, monthly
    },
    
    # ========================================================================
    # DATA COLLECTION
    # ========================================================================
    'data_collection': {
        'interval': 300,  # Request interval from MT5 (seconds)
        'cache_duration': 300,  # News sentiment cache (seconds)
        'option_cache_duration': 600,  # Option data cache (seconds)
        'max_history_bars': 100,  # Maximum bars to keep in memory
    },
    
    # ========================================================================
    # LOGGING
    # ========================================================================
    'logging': {
        'log_dir': str(PROJECT_ROOT / 'Logs'),
        'log_file': 'server.log',
        'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
        'max_log_size': 10485760,  # 10MB
        'backup_count': 5,
    },
    
    # ========================================================================
    # API & WEBHOOK SETTINGS
    # ========================================================================
    'notifications': {
        'telegram': {
            'enabled': False,
            'bot_token': 'YOUR_BOT_TOKEN_HERE',
            'chat_id': 'YOUR_CHAT_ID_HERE',
        },
        'line_notify': {
            'enabled': False,
            'token': 'YOUR_LINE_TOKEN_HERE',
        },
        'discord': {
            'enabled': False,
            'webhook_url': 'YOUR_WEBHOOK_URL_HERE',
        },
        'email': {
            'enabled': False,
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'sender': 'your_email@gmail.com',
            'password': 'YOUR_PASSWORD_HERE',
            'recipients': ['recipient@email.com'],
        }
    },
    
    # ========================================================================
    # STRATEGY PARAMETERS
    # ========================================================================
    'strategy': {
        'name': 'Hybrid EA V1.0',
        'description': 'Multi-source analysis EA (Technical + News + Options + AI)',
        'version': '1.0.0',
        'trading_session': 'London',  # London, NewYork, Tokyo, Sydney, ALL
        'max_trades_per_day': 5,
        'max_open_positions': 2,
        'use_trailing_stop': True,
        'trailing_stop_distance': 30,  # In pips
    },
    
    # ========================================================================
    # BACKTEST PARAMETERS (for future use)
    # ========================================================================
    'backtest': {
        'enabled': False,
        'start_date': '2024-01-01',
        'end_date': '2024-12-31',
        'initial_balance': 10000,
        'commission': 0.0001,  # 1 pip commission
    },
    
    # ========================================================================
    # SECURITY
    # ========================================================================
    'security': {
        'api_key_required': False,
        'allowed_ips': ['127.0.0.1', 'localhost'],
        'enable_cors': True,
    },
}

# ============================================================================
# Environment Variable Overrides
# ============================================================================
# You can override config values with environment variables
# Example: HYBRID_EA_OLLAMA_URL=http://192.168.1.100:11434

ENV_OVERRIDES = {
    'HYBRID_EA_OLLAMA_URL': 'ollama_url',
    'HYBRID_EA_OLLAMA_MODEL': 'ollama_model',
    'HYBRID_EA_SERVER_HOST': 'server_host',
    'HYBRID_EA_SERVER_PORT': 'server_port',
    'HYBRID_EA_DEBUG': 'debug_mode',
}

# Apply environment variable overrides
for env_var, config_key in ENV_OVERRIDES.items():
    value = os.getenv(env_var)
    if value:
        # Handle different data types
        if config_key == 'server_port':
            CONFIG[config_key] = int(value)
        elif config_key == 'debug_mode':
            CONFIG[config_key] = value.lower() in ['true', '1', 'yes']
        else:
            CONFIG[config_key] = value

# ============================================================================
# OLLAMA MODEL RECOMMENDATIONS
# ============================================================================
"""
For trading analysis, we recommend:

1. Mistral (Default - Recommended)
   - Size: ~7B
   - Speed: Fast
   - Quality: Excellent for analysis
   - Command: ollama run mistral

2. Neural-Chat
   - Size: ~7B
   - Speed: Fast
   - Quality: Good for conversational analysis
   - Command: ollama run neural-chat

3. Dolphin-Mixtral
   - Size: ~46B
   - Speed: Slower
   - Quality: Excellent but resource intensive
   - Command: ollama pull dolphin-mixtral

4. OpenChat
   - Size: ~7B
   - Speed: Fast
   - Quality: Good alternative
   - Command: ollama run openchat

Installation:
    ollama pull mistral
    ollama run mistral
"""

# ============================================================================
# OLLAMA INSTALLATION INSTRUCTIONS
# ============================================================================
"""
To use this system, you need to have Ollama installed and running:

1. Download Ollama from: https://ollama.ai
2. Install it on your machine
3. Run Ollama in background: ollama serve
4. Pull a model: ollama pull mistral
5. Verify installation:
   - Open terminal
   - Run: curl http://localhost:11434/api/tags
   - Should return list of available models

If Ollama is running on different machine:
    Change 'ollama_url' in CONFIG to that machine's IP:
    CONFIG['ollama_url'] = 'http://192.168.1.100:11434'
"""


def get_config(key_path: str, default=None):
    """
    Get configuration value using dot notation
    Example: get_config('trading.default_position_size')
    """
    keys = key_path.split('.')
    value = CONFIG
    
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key)
        else:
            return default
    
    return value if value is not None else default


def print_config():
    """Print current configuration"""
    import json
    
    # Create a copy for safe printing (hide sensitive data)
    display_config = CONFIG.copy()
    
    # Hide sensitive keys
    if 'notifications' in display_config:
        for service in display_config['notifications']:
            if isinstance(display_config['notifications'][service], dict):
                if 'token' in display_config['notifications'][service]:
                    display_config['notifications'][service]['token'] = '***HIDDEN***'
                if 'api_key' in display_config['notifications'][service]:
                    display_config['notifications'][service]['api_key'] = '***HIDDEN***'
                if 'password' in display_config['notifications'][service]:
                    display_config['notifications'][service]['password'] = '***HIDDEN***'
    
    print(json.dumps(display_config, indent=2))


if __name__ == '__main__':
    print_config()
