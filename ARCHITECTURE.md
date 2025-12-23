# System Architecture Documentation

## 📐 System Overview

Hybrid EA เป็นระบบการเทรดแบบ 3-Tier ที่รวมเอาข้อมูลจากหลายแหล่งและใช้ AI ในการตัดสินใจ

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Hybrid EA System                            │
└─────────────────────────────────────────────────────────────────────┘

LAYER 1: Data Collection
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
┌─────────────┐    ┌──────────────┐    ┌────────────────┐
│   MT5 EA    │    │ News Sources │    │ Options Market │
│  Technical  │    │  Sentiment   │    │     Data       │
│  Data       │    │  Analysis    │    │  Put/Call      │
└──────┬──────┘    └──────┬───────┘    └────────┬───────┘
       │                  │                     │
       │         OHLC, Indicators              │
       │      Murray Math, Pivots              │
       │      RSI, MACD                        │
       │                  │                     │
       └──────────────────┼─────────────────────┘
                          │
                          ↓
LAYER 2: Data Bridge
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
       ┌─────────────────────────────────┐
       │    Python Backend Server        │
       │  (Flask on port 5000)          │
       │                                 │
       │  - Data aggregation            │
       │  - Caching                      │
       │  - Request processing          │
       │  - Signal generation           │
       └────────────┬────────────────────┘
                    │
                    ├─→ Fetches News
                    ├─→ Fetches Options Data
                    └─→ Sends to AI
                          │
                          ↓
LAYER 3: AI Analysis
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
       ┌──────────────────────────────────┐
       │   Ollama Local AI                │
       │  (on port 11434)                │
       │                                  │
       │  - Mistral / Neural-Chat        │
       │  - Advanced Analysis            │
       │  - Signal Generation            │
       │  - Risk Assessment              │
       └────────────┬─────────────────────┘
                    │
                    │ Returns: JSON Signal
                    │ {"action": "BUY/SELL",
                    │  "entry": X,
                    │  "sl": Y,
                    │  "tp": Z,
                    │  "confidence": W%}
                    │
                    ↓
LAYER 4: Execution
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
       ┌──────────────────────────────────┐
       │    MetaTrader 5 EA               │
       │  (Executes trades)               │
       │                                  │
       │  - Validates signals             │
       │  - Opens/closes orders          │
       │  - Manages risk                 │
       │  - Logs results                 │
       └──────────────────────────────────┘
```

## 🔄 Data Flow Sequence

```
1. COLLECTION PHASE (Every 5 minutes or on tick)
   ├─ MT5 EA reads OHLC data
   ├─ Calculate technical indicators
   │  ├─ Murray Math
   │  ├─ Pivot Points
   │  ├─ RSI(14)
   │  └─ MACD
   └─ Pack into JSON and send to Python

2. AGGREGATION PHASE (Python Backend)
   ├─ Receive MT5 data
   ├─ Cache technical data
   ├─ Fetch external data in parallel:
   │  ├─ News sentiment (ForexFactory)
   │  ├─ Options data (Put/Call ratio)
   │  └─ Economic calendar
   └─ Prepare combined payload

3. ANALYSIS PHASE (Ollama AI)
   ├─ Build comprehensive prompt
   ├─ Send to Ollama model
   ├─ Model analyzes:
   │  ├─ Technical setup
   │  ├─ News impact
   │  ├─ Options sentiment
   │  └─ Risk/Reward
   └─ Return JSON decision

4. PROCESSING PHASE (Signal Processor)
   ├─ Validate AI decision
   ├─ Apply risk management filters
   ├─ Calculate position size
   ├─ Check confidence threshold
   └─ Generate final trading signal

5. EXECUTION PHASE (MT5 EA)
   ├─ Receive signal from Python
   ├─ Validate signal
   ├─ Open trade (if action = BUY/SELL)
   ├─ Set stop loss and take profit
   ├─ Log results
   └─ Wait for next cycle
```

## 📁 Directory Structure

```
d:\AI EA\Ollama\
│
├── MQL5/                          # MetaTrader 5 Scripts
│   └── HybridEA_V1.mq5           # Main Expert Advisor
│
├── Python/                        # Python Backend
│   ├── server.py                 # Flask main server
│   ├── ollama_integration.py      # Ollama interface
│   ├── data_fetcher.py           # News & Options fetcher
│   ├── signal_processor.py        # Trading signal generator
│   ├── config.py                 # Configuration
│   └── requirements.txt           # Dependencies
│
├── Config/                        # Configuration files
│   ├── ADVANCED_CONFIG.md        # Advanced settings
│   └── config.json (optional)    # Alternative config format
│
├── Logs/                          # Application logs
│   ├── server.log                # Main server log
│   └── trading_history.db (optional) # Historical trades
│
├── README.md                      # Full documentation
├── QUICKSTART.md                  # Quick start guide
├── start_system.bat               # Launcher script
├── setup.bat                      # Setup script
│
└── ARCHITECTURE.md                # This file
```

## 🔌 API Endpoints

### Python Backend (Port 5000)

#### 1. Health Check
```
GET /health
Response: {"status": "ok", "timestamp": "...", "version": "1.0"}
```

#### 2. Main Analysis Endpoint
```
POST /api/analyze
Content-Type: application/json

Request Body (from MT5):
{
  "symbol": "EURUSD",
  "timestamp": 1234567890,
  "ohlc": {
    "open": 1.0850,
    "high": 1.0860,
    "low": 1.0840,
    "close": 1.0855
  },
  "price": {"bid": 1.0850, "ask": 1.0851},
  "murray_math": {"high": 1.0900, "mid": 1.0825, "low": 1.0750},
  "pivot": {"pivot": 1.0840, "support1": 1.0800, "resistance1": 1.0880},
  "indicators": {"rsi14": 55.2, "macd_main": 0.0025, "macd_signal": 0.0020}
}

Response:
{
  "action": "BUY|SELL|HOLD",
  "entry": 1.0850,
  "stop_loss": 1.0800,
  "take_profit": 1.0920,
  "position_size": 0.1,
  "confidence": 75,
  "bias": "BULLISH",
  "risk_reward_ratio": 2.0,
  "reasoning": "...",
  "validation": {"is_valid": true, "warnings": [], "errors": []}
}
```

#### 3. Status Endpoint
```
GET /api/status
Response: Last analysis data and timestamp
```

#### 4. Configuration Endpoint
```
GET /api/config
Response: Current system configuration
```

#### 5. Logs Endpoint
```
GET /api/logs?lines=50
Response: Recent server logs
```

## 🛠️ Component Details

### MQL5 EA (HybridEA_V1.mq5)

**Purpose**: Data collection and trade execution

**Key Functions**:
- `OnInit()`: Initialize EA
- `OnTick()`: Main loop (triggered on every tick)
- `CollectAndSendData()`: Gather technical data and send to Python
- `CalculateMurrayHigh/Low()`: Murray Math calculation
- `CalculatePivot()`: Pivot point calculation
- `PrepareJSON()`: Format data as JSON
- `SendToServer()`: HTTP request to Python backend
- `ExecuteTradeSignal()`: Open/close trades based on signal

**Key Parameters**:
- `g_ServerURL`: Python server address (default: localhost:5000)
- `g_TimeFrame`: Analysis timeframe (default: H1)
- `g_LotSize`: Trade size (default: 0.1 lot)
- `g_StopLoss`: Stop loss distance in pips (default: 50)
- `g_TakeProfit`: Take profit distance in pips (default: 100)

### Python Backend (server.py)

**Purpose**: Bridge between MT5 and AI

**Main Routes**:
- `/health`: System health check
- `/api/analyze`: Main analysis endpoint
- `/api/status`: Current status
- `/api/config`: Configuration retrieval
- `/api/logs`: Log viewing

**Key Features**:
- Flask REST API
- CORS support
- Thread-safe data handling
- Comprehensive logging
- Error handling

### Ollama Integration (ollama_integration.py)

**Purpose**: Interface with local AI model

**Key Methods**:
- `health_check()`: Verify Ollama is running
- `build_analysis_prompt()`: Create comprehensive prompt
- `analyze()`: Send data to AI and get decision
- `get_model_info()`: Get model details
- `list_available_models()`: Show available models

**Supported Models**:
- mistral (recommended)
- neural-chat
- dolphin-mixtral
- openchat
- llama2

### Data Fetcher (data_fetcher.py)

**Components**:

1. **NewsFetcher**
   - Fetch from ForexFactory Economic Calendar
   - Analyze news impact
   - Cache sentiment data
   - Methods:
     - `fetch_sentiment()`: Get news sentiment
     - `_fetch_forexfactory()`: ForexFactory scraping
     - `_combine_sentiment()`: Merge multiple sources

2. **OptionDataFetcher**
   - Fetch Put/Call ratios
   - Get Open Interest data
   - Analyze options sentiment
   - Methods:
     - `fetch_option_data()`: Main fetch method
     - `_fetch_crypto_options()`: Crypto options
     - `_fetch_stock_options()`: Stock options
     - `analyze_put_call_ratio()`: Signal interpretation

### Signal Processor (signal_processor.py)

**Purpose**: Convert AI decisions to trading signals

**Key Methods**:
- `process()`: Main processing function
- `_validate_signal()`: Validate before sending to MT5
- `filter_signal()`: Apply risk filters
- `apply_money_management()`: Dynamic position sizing

**Validation Checks**:
- Price levels correctness
- Risk/Reward ratio
- Stop loss distance
- Take profit distance
- Confidence threshold

## 🔐 Security Considerations

1. **API Security**
   - No authentication by default (localhost only)
   - Enable CORS for MT5 access only
   - Validate all incoming JSON data

2. **Ollama Security**
   - Runs locally (no external exposure needed)
   - Default: accessible only on localhost:11434
   - Can be restricted to specific IP ranges

3. **Data Protection**
   - Logs contain trading decisions (keep secure)
   - No sensitive API keys in logs
   - Database permissions (if used)

## 🚀 Performance Optimization

1. **Caching Strategy**
   ```
   News sentiment: 5 minutes cache
   Options data: 10 minutes cache
   Technical data: Real-time (no cache)
   ```

2. **Parallel Processing**
   - News fetching runs in parallel with options
   - Doesn't block MT5 requests

3. **Model Selection**
   - Mistral: Fast (~5 seconds per analysis)
   - Neural-Chat: Balanced (~7 seconds)
   - Dolphin-Mixtral: Slow but accurate (~15 seconds)

4. **Request Timing**
   - Default: 5 minutes between requests
   - Adjustable via `g_RequestInterval`

## 📊 Example Analysis Scenario

```
Timeline: 09:00 UTC on EURUSD H1

09:00:00 ┌─ MT5 reads:
         │  Open: 1.0850
         │  High: 1.0860
         │  Low: 1.0840
         │  Close: 1.0855
         │  RSI14: 55 (neutral)
         │  MACD: Bullish crossover
         └─ Sends JSON to Python

09:00:02 ┌─ Python receives data
         │  Caches technical data
         │  Spawns threads for:
         │  ├─ News sentiment
         │  ├─ Options data
         │  └─ Ollama request
         └─

09:00:05 ┌─ News fetcher returns:
         │  "2 high-impact events coming"
         │  Sentiment: NEUTRAL
         └─

09:00:07 ┌─ Options fetcher returns:
         │  Put/Call ratio: 1.8
         │  Signal: Contrarian (BULLISH)
         └─

09:00:10 ┌─ Ollama returns analysis:
         │  Action: BUY
         │  Entry: 1.0850
         │  SL: 1.0800
         │  TP: 1.0920
         │  Confidence: 75%
         │  RR Ratio: 2.0
         └─

09:00:11 ┌─ Signal Processor validates:
         │  ✓ Confidence > 60%
         │  ✓ RR Ratio > 1.0
         │  ✓ Price levels logical
         │  Final decision: BUY
         └─

09:00:12 ┌─ MT5 EA receives signal
         │  ✓ Validates locally
         │  ✓ Opens BUY position
         │  ✓ Sets SL at 1.0800
         │  ✓ Sets TP at 1.0920
         │  ✓ Logs action
         └─

09:00:13 ← Trade is now LIVE
```

## 🔍 Debugging Tips

1. **Check if Ollama is running**:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. **Check if Python server is running**:
   ```bash
   curl http://localhost:5000/health
   ```

3. **View real-time logs**:
   ```bash
   Get-Content d:\AI EA\Ollama\Logs\server.log -Tail 20 -Wait
   ```

4. **Check MT5 Expert tab** for error messages

5. **Enable debug mode** in config.py for verbose logging

## 📈 Future Enhancements

1. **Machine Learning**
   - Train model on historical performance
   - Dynamic model retraining

2. **Multiple Timeframes**
   - Analyze M5, M15, M30, H1, H4, D1 simultaneously
   - Multi-timeframe confirmation

3. **Portfolio Trading**
   - Trade multiple symbols concurrently
   - Correlation analysis

4. **Advanced Risk Management**
   - Dynamic position sizing
   - Equity curve smoothing
   - Drawdown protection

5. **Web Dashboard**
   - Real-time monitoring
   - Performance metrics
   - Live chat for signals

6. **Mobile Notifications**
   - Telegram integration
   - Discord webhooks
   - Email alerts

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-22
