# 🚀 Quick Start Guide - ติดตั้งและเริ่มต้นใช้งาน

ไฟล์นี้มี step-by-step guide เพื่อให้ระบบทำงาน ใน 15 นาที

## ⏱️ ขั้นตอนการติดตั้ง (15 นาที)

### 1️⃣ ติดตั้ง Ollama (5 นาที)

**Windows:**
```
1. ไปที่ https://ollama.ai
2. ดาวน์โหลด Windows installer
3. รัน installer และติดตั้งโดยเลือก "Install"
4. เมื่อติดตั้งเสร็จ PowerShell จะ open โดยอัตโนมัติ
5. ปิด PowerShell ทั้งหมด
```

**ตรวจสอบการติดตั้ง:**
```bash
# เปิด PowerShell ใหม่
ollama --version

# ควรแสดง: ollama version X.X.X
```

### 2️⃣ ดาวน์โหลด Model (3 นาที)

```bash
# PowerShell (รันเป็น Administrator)
ollama pull mistral

# ข้อมูลจะเริ่มดาวน์โหลด (~4GB)
# กำลังดาวน์โหลด... 100%
# Success!
```

**ตัวเลือก Model:**
- `ollama pull mistral` ✅ (แนะนำ - เร็ว)
- `ollama pull neural-chat` (ดี)
- `ollama pull llama2` (ดี แต่ช้ากว่า)

### 3️⃣ ติดตั้ง Python Packages (3 นาที)

```bash
# PowerShell / Command Prompt
cd "d:\AI EA\Ollama\Python"

# ติดตั้ง dependencies
pip install -r requirements.txt

# ควรจะเห็น: "Successfully installed..."
```

**ตรวจสอบการติดตั้ง:**
```bash
pip list | grep Flask
# ควรแสดง Flask version
```

### 4️⃣ ตั้งค่า Configuration (2 นาที)

```
1. เปิดไฟล์: d:\AI EA\Ollama\Python\config.py
2. ตรวจสอบการตั้งค่า:
   - ollama_url: 'http://localhost:11434' ✓
   - ollama_model: 'mistral' ✓
   - server_port: 5000 ✓
3. ถ้าถูกต้อง ให้ save ไฟล์
```

### 5️⃣ ตั้งค่า MQL5 EA (2 นาที)

```
1. เปิด MetaTrader 5
2. File → Open Data Folder
3. สร้าง/ไปที่ folder: MQL5\Experts
4. Copy ไฟล์ HybridEA_V1.mq5 จาก d:\AI EA\Ollama\MQL5\ ไปที่นี่
5. ใน MT5: Tools → Compile (เลือกไฟล์ HybridEA_V1.mq5)
6. ควรเห็น: "Successfully compiled"
```

---

## 🎬 วิธีเริ่มการใช้งาน (Daily Start)

### ขั้น 1: เริ่มต้น Ollama
```bash
# PowerShell
ollama serve

# ควรจะเห็น:
# > Using GPU nvidia
# > Listening on 127.0.0.1:11434
```

**⏸️ ให้ Ollama window เปิดไว้ตลอด**

---

### ขั้น 2: เริ่มต้น Python Server
```bash
# PowerShell ใหม่
cd "d:\AI EA\Ollama\Python"
python server.py

# ควรจะเห็น:
# * Running on http://127.0.0.1:5000
# Press CTRL+C to quit
```

**⏸️ ให้ Server window เปิดไว้ตลอด**

---

### ขั้น 3: เริ่มต้น MT5 EA
```
1. เปิด MetaTrader 5
2. Navigator → Experts (ด้านซ้าย)
3. หา "HybridEA_V1" และ double-click
4. ตั้งค่า Input Parameters:
   
   💰 Trading Parameters:
   - g_Symbol: 0 (ใช้สัญลักษณ์ปัจจุบัน)
   - g_TimeFrame: 60 (H1 = 1 hour)
   - g_AutoTrade: true (เทรดอัตโนมัติ)
   - g_LotSize: 0.1 (0.1 lot ต่อการเทรด)
   - g_StopLoss: 50 (50 pips)
   - g_TakeProfit: 100 (100 pips)
   
   ⚙️ System Parameters:
   - g_ServerURL: http://localhost:5000
   - g_ServerEndpoint: /api/analyze
   - g_RequestInterval: 300 (ทุก 5 นาที)
   - g_Debug: true (ดูรายละเอียด)

5. กด OK เพื่อรัน EA บน Chart
```

**ควรเห็น:**
```
[INIT] Hybrid EA Started on EURUSD TF: 60
[DATA] Sending to server: {...}
[RESPONSE] Code: 200 Data: {...}
[SIGNAL] Buy signal received
```

---

## ✅ ตรวจสอบการทำงาน

### 1️⃣ ตรวจสอบ Ollama
```bash
# PowerShell - ในขณะที่ ollama serve กำลังรัน
curl http://localhost:11434/api/tags

# ควรแสดง:
# {"models":[{"name":"mistral:latest",...}]}
```

### 2️⃣ ตรวจสอบ Python Server
```bash
# PowerShell ใหม่
curl http://localhost:5000/health

# ควรแสดง:
# {"status":"ok","timestamp":"...","version":"1.0"}
```

### 3️⃣ ตรวจสอบ MT5
```
1. เปิด Expert tab ใน MT5 (ที่ด้านล่าง)
2. ควรเห็น log messages:
   - [INIT] Hybrid EA Started
   - [DATA] Sending to server
   - [RESPONSE] Code: 200
```

---

## 🎯 แบบจำลองการทำงานในวันแรก

```
Time      System Status              What to Do
────────────────────────────────────────────────────
09:00     Ollama serve              ✓ Start
          Python server.py          ✓ Start
          MT5 open                  ✓ Open
          EA attached               ✓ Attach to EURUSD H1

09:05     EA sends first data       Wait for response
          AI analyzing              (15-30 seconds)

09:10     Signal received           ✓ Check chart
          Entry point shown         ✓ Check Expert tab

09:15     Trade opened (optional)   Monitor position
          or HOLD signal            
```

---

## 🔧 Troubleshooting

### ❌ "Ollama service not running"
```bash
# ตรวจสอบว่า ollama serve เปิดหรือไม่
# ถ้าไม่เปิด:
ollama serve

# ถ้ายังไม่ได้: Restart Ollama
# - ปิด ollama window ทั้งหมด
# - ปิด PowerShell ทั้งหมด
# - เปิด PowerShell ใหม่
# - รัน: ollama serve
```

### ❌ "Python server not responding"
```bash
# ตรวจสอบ port 5000
netstat -ano | findstr :5000

# ถ้ามี process ใช้ port นั้น ให้ kill:
taskkill /PID [PID_NUMBER] /F

# เริ่มต้น server ใหม่:
python server.py
```

### ❌ "MT5 EA ไม่เชื่อมต่อ"
```
1. ตรวจสอบ Expert tab สำหรับ error messages
2. ตรวจสอบ g_ServerURL: http://localhost:5000
3. ตรวจสอบ firewall ไม่ขัดกั้น port 5000
4. ทดสอบ curl http://localhost:5000/health
```

### ❌ "Model ไม่พบ"
```bash
# ดาวน์โหลด model ใหม่
ollama pull mistral

# แก้ config.py:
CONFIG['ollama_model'] = 'mistral'
```

---

## 📊 ดูผลลัพธ์

### ดู Server Logs
```bash
# PowerShell (ใน Python folder)
tail -f ../Logs/server.log

# หรือใช้ Get-Content
Get-Content ../Logs/server.log -Tail 20 -Wait
```

### ดู MT5 Expert Tab
```
1. ที่ด้านล่าง MT5 คลิก Expert tab
2. ควรเห็น log ของ EA:
   - [DATA] Sending to server...
   - [RESPONSE] Code: 200...
   - [SIGNAL] Action: BUY/SELL/HOLD
```

---

## 📈 การเพิ่มพลัง (Optional)

### ใช้ Model ที่ดีขึ้น
```bash
# สำหรับการวิเคราะห์ที่ลึกยิ่งขึ้น:
ollama pull neural-chat

# แล้วแก้ config.py:
CONFIG['ollama_model'] = 'neural-chat'
```

### เพิ่มความเร็ว
```python
# ใน config.py ลด cache:
'cache_duration': 180,  # 3 นาที แทน 5
'option_cache_duration': 300,  # 5 นาที แทน 10
```

---

## ✨ ขั้นตอนเสร็จสิ้น!

หากทำตามครบทั้งขั้นตอน ระบบควรจะ:

✅ Ollama ทำงานและเชื่อมต่อ  
✅ Python Server ทำงานบน port 5000  
✅ MT5 EA เชื่อมต่อและส่งข้อมูล  
✅ AI วิเคราะห์และส่งสัญญาณกลับ  
✅ Trade signals แสดงใน Expert tab  

---

## 🎓 ขั้นตอนถัดไป

1. **ทดสอบบน Demo Account ก่อน** (เสมอ!)
2. **ปรับ parameters** ให้เหมาะกับสไตล์การเทรด
3. **สังเกตผลลัพธ์** เป็นเวลา 1-2 สัปดาห์
4. **ติดตั้งการแจ้งเตือน** (Telegram/Discord) ถ้าต้องการ
5. **เขียน log ของการเทรด** เพื่อ analyze

---

**ขั้นตอนการติดตั้งเสร็จสิ้น! 🎉**

หากมีปัญหา ดูไฟล์ [README.md](README.md) สำหรับรายละเอียดเพิ่มเติม
