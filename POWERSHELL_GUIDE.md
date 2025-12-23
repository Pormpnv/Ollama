# PowerShell Navigation Guide

## ✅ Fixing: "d:\AI is not recognized"

### The Problem
PowerShell sees the space in `d:\AI EA\Ollama\Python` and splits it, thinking you're trying to run `d:\AI` as a command.

```
❌ WRONG:  d:\AI EA\Ollama\Python
✅ RIGHT:  cd "d:\AI EA\Ollama\Python"
```

---

## 🔧 Solutions

### Solution 1: Use Quotes (Recommended)
```powershell
cd "d:\AI EA\Ollama\Python"
```

### Solution 2: Use Backtick Escape
```powershell
cd d:\AI` EA\Ollama\Python
```

### Solution 3: Use Set-Location
```powershell
Set-Location -Path "d:\AI EA\Ollama\Python"
```

---

## 📋 Common Commands with Spaces

### Navigate to Python Folder
```powershell
cd "d:\AI EA\Ollama\Python"
```

### Install Dependencies
```powershell
cd "d:\AI EA\Ollama\Python"
pip install -r requirements.txt
```

### Run Python Server
```powershell
cd "d:\AI EA\Ollama\Python"
python server.py
```

### View Config File
```powershell
notepad "d:\AI EA\Ollama\Python\config.py"
```

### View Logs
```powershell
Get-Content "d:\AI EA\Ollama\Logs\server.log" -Tail 50
```

---

## 💡 Tips for PowerShell with Spaces

### 1. Always Quote Paths with Spaces
```powershell
✅ cd "C:\Program Files\Python"
❌ cd C:\Program Files\Python
```

### 2. Use Tab Autocomplete
Type the beginning and press Tab:
```powershell
cd "d:\AI
[Press Tab - PowerShell auto-completes and adds quotes if needed]
```

### 3. Right-Click + Open PowerShell Here
In Windows Explorer:
1. Navigate to `d:\AI EA\Ollama\Python`
2. Right-click in empty space
3. Select "Open PowerShell window here"
4. No need to type cd command!

### 4. Use Shift + Right-Click for More Options
Some Windows versions show additional options like "Open PowerShell as Administrator"

---

## 🚀 Quick Setup Commands

### Copy-paste friendly commands:

**Step 1: Navigate to Python folder**
```powershell
cd "d:\AI EA\Ollama\Python"
```

**Step 2: Install dependencies**
```powershell
pip install -r requirements.txt
```

**Step 3: Start server**
```powershell
python server.py
```

---

## ⚠️ Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `d:\AI : not recognized` | Missing quotes | Use: `cd "d:\AI EA\Ollama\Python"` |
| `The file cannot be found` | Wrong path | Check path spelling with `dir "d:\AI EA"` |
| `Permission denied` | Admin needed | Run PowerShell as Administrator |
| `No such file or directory` | Different location | Verify file exists first |

---

## 📁 Full Directory Reference

```
d:\AI EA\Ollama\
├── MQL5\
│   └── HybridEA_V1.mq5          Navigate: cd "d:\AI EA\Ollama\MQL5"
│
├── Python\
│   ├── server.py                Navigate: cd "d:\AI EA\Ollama\Python"
│   ├── config.py
│   ├── requirements.txt
│   └── ...other files
│
├── Logs\                        Navigate: cd "d:\AI EA\Ollama\Logs"
│   └── server.log
│
└── ...documentation
```

---

## ✅ Test Your Setup

### Test 1: Navigate to folder
```powershell
cd "d:\AI EA\Ollama\Python"
ls                    # List files - should show server.py, config.py, etc.
```

### Test 2: Check pip installed
```powershell
cd "d:\AI EA\Ollama\Python"
pip list              # Should show Flask, requests, beautifulsoup4, etc.
```

### Test 3: Check python
```powershell
python --version      # Should show Python 3.8+
```

### Test 4: View config
```powershell
notepad "d:\AI EA\Ollama\Python\config.py"
```

---

## 🎯 Now You Can:

1. **Navigate to folder with spaces** ✅
2. **Run pip install** ✅
3. **Start Python server** ✅
4. **View and edit files** ✅
5. **Check logs** ✅

---

## 📞 Still Having Issues?

### For "cd" command not working:
```powershell
# Test if PowerShell recognizes the folder
Test-Path "d:\AI EA\Ollama\Python"
# Should return: True

# If False, check spelling and try:
Get-ChildItem "d:\AI EA"
```

### For "pip" command not working:
```powershell
# Verify Python is installed
python --version

# Verify pip is available
pip --version

# If not found, reinstall Python with pip option checked
```

### For "python server.py" not working:
```powershell
# First navigate to the folder
cd "d:\AI EA\Ollama\Python"

# Then run with full python path if needed
& "C:\Program Files\Python311\python.exe" server.py
```

---

**Helpful Tip**: Save this guide for quick reference when working with paths containing spaces! 📌
