# Quick Reference Card - PowerShell Commands

## 🚀 One-Command Quick Start

### Copy and paste these commands in order:

```powershell
# 1. Download model
ollama pull mistral

# 2. Install Python packages
cd "d:\AI EA\Ollama\Python"
pip install -r requirements.txt

# 3. Done! Now run these in separate windows:

# Window 1:
ollama serve

# Window 2:
cd "d:\AI EA\Ollama\Python"
python server.py

# Window 3:
# Open MetaTrader 5 and attach EA
```

---

## 📋 All Commands with Proper Syntax

### System Commands

| Action | Command |
|--------|---------|
| Download Ollama model | `ollama pull mistral` |
| List models | `ollama list` |
| Start Ollama server | `ollama serve` |
| Run a model directly | `ollama run mistral "prompt here"` |

### Python Commands

| Action | Command |
|--------|---------|
| Navigate to Python folder | `cd "d:\AI EA\Ollama\Python"` |
| Install packages | `pip install -r requirements.txt` |
| Start server | `python server.py` |
| Check Python version | `python --version` |
| List installed packages | `pip list` |

### Testing Commands

| Action | Command |
|--------|---------|
| Test Ollama | `curl http://localhost:11434/api/tags` |
| Test Python server | `curl http://localhost:5000/health` |
| View logs (live) | `Get-Content "d:\AI EA\Ollama\Logs\server.log" -Tail 50 -Wait` |
| Find process on port 5000 | `netstat -ano \| findstr :5000` |
| Kill process | `taskkill /PID [ID] /F` |

### File Operations

| Action | Command |
|--------|---------|
| View config | `notepad "d:\AI EA\Ollama\Python\config.py"` |
| View logs | `notepad "d:\AI EA\Ollama\Logs\server.log"` |
| List files | `ls "d:\AI EA\Ollama\Python"` |
| Open folder | `explorer "d:\AI EA\Ollama"` |

---

## ⚡ Common Tasks

### Task 1: Install Everything
```powershell
# 1. Install Ollama model
ollama pull mistral

# 2. Go to Python folder and install
cd "d:\AI EA\Ollama\Python"
pip install -r requirements.txt

# Done!
```

### Task 2: Start Full System
```powershell
# Terminal 1
ollama serve

# Terminal 2 (new PowerShell)
cd "d:\AI EA\Ollama\Python"
python server.py

# Terminal 3
# Open MetaTrader 5, attach EA
```

### Task 3: Check Everything Works
```powershell
# Test Ollama
curl http://localhost:11434/api/tags
# Should return JSON with models

# Test Python Server
curl http://localhost:5000/health
# Should return JSON with status "ok"

# View logs
Get-Content "d:\AI EA\Ollama\Logs\server.log" -Tail 20
```

### Task 4: Troubleshoot Ports
```powershell
# Find what's using port 5000
netstat -ano | findstr :5000

# Kill the process (replace XXXX with PID number)
taskkill /PID XXXX /F

# Restart server
cd "d:\AI EA\Ollama\Python"
python server.py
```

---

## 🔑 Key Points to Remember

1. **Always use quotes** around paths with spaces:
   ```powershell
   ✅ cd "d:\AI EA\Ollama\Python"
   ❌ cd d:\AI EA\Ollama\Python
   ```

2. **Open separate terminals** for each component:
   - Terminal 1: `ollama serve`
   - Terminal 2: `python server.py`
   - Terminal 3: MetaTrader 5

3. **Keep terminals open** while trading:
   - Don't close Ollama window
   - Don't close Python window
   - Either can be minimized

4. **Check port availability** if commands fail:
   ```powershell
   netstat -ano | findstr :5000
   netstat -ano | findstr :11434
   ```

---

## 🆘 Error Solutions

### Error: "d:\AI is not recognized"
```powershell
❌ You typed: d:\AI EA\Ollama\Python
✅ Do this: cd "d:\AI EA\Ollama\Python"
```

### Error: "pip not found"
```powershell
# Make sure Python is installed and in PATH
python --version

# If not found, reinstall Python with "Add Python to PATH" checked
```

### Error: "Port 5000 already in use"
```powershell
# Find what's using it
netstat -ano | findstr :5000

# Kill it (replace XXXX with PID)
taskkill /PID XXXX /F

# Try again
cd "d:\AI EA\Ollama\Python"
python server.py
```

### Error: "Cannot find module Flask"
```powershell
# Go to Python folder and reinstall
cd "d:\AI EA\Ollama\Python"
pip install -r requirements.txt

# If still not working:
pip uninstall Flask -y
pip install Flask==2.3.3
```

---

## 📌 Save This Reference!

Print this card or save it on your desktop for quick access while working with the system.

---

**Last Updated**: 2025-01-22  
**For full documentation**: See README.md and QUICKSTART.md
