# Installation & Verification Checklist

## ✅ Pre-Installation Requirements

- [ ] Windows 7 or higher (or equivalent OS)
- [ ] MetaTrader 5 installed and working
- [ ] Python 3.8+ (downloadable from python.org)
- [ ] Internet connection for downloading components
- [ ] 8GB+ RAM recommended (4GB minimum)
- [ ] 2GB+ free disk space

## ✅ Step 1: Install Ollama

- [ ] Visit https://ollama.ai
- [ ] Download Windows installer
- [ ] Run installer with administrator privileges
- [ ] Wait for installation to complete
- [ ] Test: Open PowerShell and run `ollama --version`
- [ ] Expected output: `ollama version X.X.X`

## ✅ Step 2: Download AI Model

- [ ] Open PowerShell
- [ ] Run: `ollama pull neural-chat`
- [ ] Wait for download (~4GB, may take 10-15 minutes)
- [ ] Expected output: `pulling manifest... success`

## ✅ Step 3: Install Python Dependencies

- [ ] Open Command Prompt or PowerShell
- [ ] Navigate to: `cd "d:\AI EA\Ollama\Python"`
- [ ] Run: `pip install -r requirements.txt`
- [ ] Wait for all packages to install
- [ ] Expected output: `Successfully installed...`

## ✅ Step 4: Verify Configuration

- [ ] Open: `d:\AI EA\Ollama\Python\config.py`
- [ ] Check:
  - [ ] `ollama_url`: 'http://localhost:11434'
  - [ ] `ollama_model`: 'mistral'
  - [ ] `server_host`: '127.0.0.1'
  - [ ] `server_port`: 5000
- [ ] Save file

## ✅ Step 5: Setup MT5 EA

- [ ] Open MetaTrader 5
- [ ] File → Open Data Folder
- [ ] Navigate to: MQL5\Experts
- [ ] Copy `HybridEA_V1.mq5` from `d:\AI EA\Ollama\MQL5\`
- [ ] Open MT5 Tools → MetaEditor
- [ ] Open the HybridEA_V1.mq5 file
- [ ] Press Compile button
- [ ] Expected output: `Compilation successful`

## ✅ System Startup

### First Time Startup

1. **Start Ollama**
   - [ ] Open PowerShell
   - [ ] Run: `ollama serve`
   - [ ] Wait for: "Listening on 127.0.0.1:11434"
   - [ ] **Leave this window open**

2. **Start Python Server**
   - [ ] Open new PowerShell/CMD
   - [ ] Navigate to: `cd "d:\AI EA\Ollama\Python"`
   - [ ] Run: `python server.py`
   - [ ] Wait for: "Running on http://127.0.0.1:5000"
   - [ ] **Leave this window open**

3. **Attach EA to MT5**
   - [ ] Open MetaTrader 5
   - [ ] Open/Select a chart (e.g., EURUSD H1)
   - [ ] Navigator → Experts → HybridEA_V1
   - [ ] Double-click or right-click → Attach
   - [ ] Set Input Parameters:
     - [ ] g_ServerURL: `http://localhost:5000`
     - [ ] g_TimeFrame: `60` (H1)
     - [ ] g_AutoTrade: `true` (or false for demo)
     - [ ] g_LotSize: `0.1`
     - [ ] g_Debug: `true`
   - [ ] Click OK
   - [ ] Watch Expert tab for startup messages

## ✅ Health Checks

### Check 1: Ollama Running
```bash
# In PowerShell
curl http://localhost:11434/api/tags

# Expected output:
# StatusCode : 200
# models    : {@{...}}
```
- [ ] Status: PASS / FAIL

### Check 2: Python Server Running
```bash
# In new PowerShell/CMD
curl http://localhost:5000/health

# Expected output:
# {"status":"ok","timestamp":"...","version":"1.0"}
```
- [ ] Status: PASS / FAIL

### Check 3: MT5 Connection
- [ ] Open MT5
- [ ] Look at Expert tab (bottom of MT5 window)
- [ ] Should see messages like:
  - [ ] "[INIT] Hybrid EA Started on EURUSD"
  - [ ] "[DATA] Sending to server: {...}"
  - [ ] "[RESPONSE] Code: 200..."
  - [ ] Status: PASS / FAIL

### Check 4: Ollama Model Loaded
```bash
# Check if mistral is loaded
ollama list

# Should show: mistral:latest (running)
```
- [ ] Status: PASS / FAIL

## ✅ First Trade Testing

### Demo Account Setup (Recommended)

1. **In MetaTrader 5**:
   - [ ] Ensure Demo Account is selected
   - [ ] Account type shows "Demo"
   - [ ] Balance is sufficient (e.g., 10,000)

2. **EA Parameters for Testing**:
   - [ ] g_AutoTrade: `false` (Manual review first)
   - [ ] g_LotSize: `0.01` (Minimum)
   - [ ] g_StopLoss: `50` (Standard)
   - [ ] g_TakeProfit: `100` (Standard)

3. **Wait for First Signal**:
   - [ ] EA sends data every 5 minutes (configurable)
   - [ ] Or on each new candle
   - [ ] Watch Expert tab for:
     - [ ] "[DATA] Sending..."
     - [ ] "[RESPONSE] Code: 200..."
     - [ ] "[SIGNAL] Action: BUY/SELL/HOLD"

4. **Review Signal**:
   - [ ] Check Expert tab message
   - [ ] See: Action, Entry, SL, TP, Confidence
   - [ ] Manually open trade if signal looks good
   - [ ] Monitor for 5-10 minutes

5. **Enable Auto Trading (Optional)**:
   - [ ] After confirming system works
   - [ ] Set g_AutoTrade: `true`
   - [ ] Watch for automatic trade execution

## ✅ Verification by Component

### MQL5 EA Checklist
- [ ] File exists: `d:\AI EA\Ollama\MQL5\HybridEA_V1.mq5`
- [ ] File compiled successfully
- [ ] EA appears in Navigator
- [ ] EA attaches to chart without errors
- [ ] Expert tab shows initialization messages

### Python Backend Checklist
- [ ] File exists: `d:\AI EA\Ollama\Python\server.py`
- [ ] All dependencies installed: `pip list`
- [ ] Server starts without errors
- [ ] /health endpoint responds with 200
- [ ] /api/config endpoint accessible
- [ ] Logs created: `d:\AI EA\Ollama\Logs\server.log`

### Ollama AI Checklist
- [ ] Ollama service installed
- [ ] Service runs without errors
- [ ] Model mistral downloaded
- [ ] /api/tags endpoint returns models
- [ ] Model responds to requests (< 30 seconds per request)

### Data Integration Checklist
- [ ] MT5 sends POST request to Python
- [ ] Python receives request (logs show "Received MT5 data")
- [ ] Python sends request to Ollama
- [ ] Ollama processes and responds
- [ ] Python sends signal back to MT5
- [ ] MT5 receives signal and processes it

## ⚠️ Troubleshooting Checklist

If something fails, check:

### "Ollama not responding"
- [ ] Is ollama serve window open?
- [ ] Try: `curl http://localhost:11434/api/tags`
- [ ] Is port 11434 open? Check firewall
- [ ] Try restarting Ollama

### "Python server not responding"
- [ ] Is Python window open?
- [ ] Try: `curl http://localhost:5000/health`
- [ ] Is port 5000 available? Run: `netstat -ano | findstr :5000`
- [ ] Kill existing process if needed
- [ ] Restart Python server

### "MT5 EA shows errors"
- [ ] Check Expert tab for error messages
- [ ] Verify g_ServerURL is correct
- [ ] Check firewall allows MT5
- [ ] Try: `curl http://localhost:5000/health` from another tool
- [ ] Check config.py hasn't been changed

### "Model not found"
- [ ] Download model: `ollama pull mistral`
- [ ] Check available models: `ollama list`
- [ ] Verify config.py has correct model name
- [ ] Try: `ollama run mistral` to test model

### "No trades are being executed"
- [ ] Check g_AutoTrade setting
- [ ] Verify confidence threshold (default: 60%)
- [ ] Check minimum risk/reward ratio
- [ ] Review Expert tab for signals
- [ ] Ensure account has sufficient balance

### "Performance is slow"
- [ ] Switch to faster model: neural-chat or mistral
- [ ] Increase request interval (g_RequestInterval)
- [ ] Close other applications to free RAM
- [ ] Check CPU/RAM usage during analysis
- [ ] Consider upgrading hardware

## ✅ Daily Startup Procedure

```
1. Open PowerShell
   └─ Run: ollama serve
   
2. Open new PowerShell
   ├─ cd "d:\AI EA\Ollama\Python"
   └─ Run: python server.py
   
3. Open MetaTrader 5
   ├─ Attach HybridEA_V1 to chart
   └─ Monitor Expert tab
   
4. Wait 5-10 minutes for first analysis
   └─ Check signal in Expert tab
   
5. Execute trades manually or set g_AutoTrade = true
   
6. Monitor positions and logs
```

## ✅ Shutdown Procedure

```
1. Close MT5 (stops EA)
2. Close Python server window
   └─ Press Ctrl+C
3. Close Ollama window
   └─ Press Ctrl+C
4. Verify all windows closed
```

## ✅ Success Criteria

System is working correctly when:

- [ ] ✅ Ollama responds to requests
- [ ] ✅ Python server is running
- [ ] ✅ MT5 EA sends data to server
- [ ] ✅ Server receives data and processes it
- [ ] ✅ Ollama AI provides analysis
- [ ] ✅ Python returns trading signal
- [ ] ✅ MT5 EA receives signal
- [ ] ✅ Expert tab shows signals with details
- [ ] ✅ Trades can be executed (manually or automatic)
- [ ] ✅ All logs are being created

## 📋 Support Information

If you still have issues:

1. **Check logs**:
   ```
   d:\AI EA\Ollama\Logs\server.log
   ```

2. **Read documentation**:
   - `README.md` - Full documentation
   - `QUICKSTART.md` - Quick start guide
   - `ARCHITECTURE.md` - System architecture

3. **Test components individually**:
   ```bash
   # Test Ollama
   curl http://localhost:11434/api/tags
   
   # Test Python
   curl http://localhost:5000/health
   
   # Test model
   ollama run mistral "Say hello"
   ```

4. **Common port conflicts**:
   ```bash
   # Find what's using port 5000
   netstat -ano | findstr :5000
   
   # Kill process if needed
   taskkill /PID [ID] /F
   ```

---

## 📊 Installation Completion Status

```
Date: ___________
Status: □ Complete □ Partial □ Failed

Completed Steps:
├─ □ Ollama installed
├─ □ Model downloaded
├─ □ Python configured
├─ □ EA compiled
├─ □ Health checks passed
├─ □ First signal received
└─ □ Trade executed

Issues Encountered:
_________________________________
_________________________________

Date Completed: ___________
First Live Trade: ___________
```

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-22
