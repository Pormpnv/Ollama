# Hybrid EA System - Expert Advisor with AI Analysis

ระบบการเทรดแบบ Hybrid ที่รวมเอา:
- **MQL5 (MT5)**: ดึงข้อมูลทางเทคนิค
- **Python Backend**: ดึงข้อมูลภายนอก + เป็นตัวกลาง
- **Ollama AI**: วิเคราะห์ข้อมูลและแนะนำการเทรด

## 📋 ข้อกำหนด (Requirements)

### สำหรับ MT5
- MetaTrader 5 (ติดตั้งแล้ว)
- MQL5 Editor (รวมมากับ MT5)

### สำหรับ Python
- Python 3.8+
- pip (Python package manager)
- Flask
- Requests
- BeautifulSoup4

### สำหรับ AI
- **Ollama** (ติดตั้งจาก https://ollama.ai)
- ขั้นต่ำ: 4GB RAM, 1GB disk space
- แนะนำ: 8GB+ RAM สำหรับ performance ที่ดี

## 🚀 การติดตั้ง

### ขั้นที่ 1: ติดตั้ง Ollama
```bash
# Windows
# ดาวน์โหลด Ollama จาก https://ollama.ai
# รัน installer

# หลังจากติดตั้ง ให้เปิด PowerShell และรัน:
ollama pull mistral
```

### ขั้นที่ 2: ติดตั้ง Python Dependencies
```bash
cd "d:\AI EA\Ollama\Python"

# สร้าง virtual environment (optional แต่แนะนำ)
python -m venv venv
venv\Scripts\activate

# ติดตั้ง packages
pip install -r requirements.txt
```

### ขั้นที่ 3: ตั้งค่า Configuration
```bash
# แก้ไขไฟล์ d:\AI EA\Ollama\Python\config.py
# ตรวจสอบการตั้งค่า Ollama URL และ Model

# ตัวอย่าง:
# CONFIG['ollama_url'] = 'http://localhost:11434'
# CONFIG['ollama_model'] = 'mistral'
```

### ขั้นที่ 4: ตั้งค่า MQL5 EA
```
1. เปิด MetaTrader 5
2. File → Open Data Folder
3. Copy ไฟล์ HybridEA_V1.mq5 ไปที่: MQL5/Experts
4. Compile ไฟล์ในเมนู: Tools → MetaEditor
5. Refresh Experts folder ใน MT5
```

## 🔧 การใช้งาน

### ขั้นที่ 1: เริ่มต้น Ollama
```bash
# PowerShell หรือ Command Prompt
ollama serve

# ควรจะเห็น: "Listening on 127.0.0.1:11434"
```

### ขั้นที่ 2: เริ่มต้น Python Server
```bash
cd "d:\AI EA\Ollama\Python"
python server.py

# ควรจะเห็น: "Running on http://127.0.0.1:5000"
```

### ขั้นที่ 3: เปิด EA บน MT5
```
1. เปิด MetaTrader 5
2. ไปที่ Navigator → Experts
3. Double-click "HybridEA_V1" เพื่อใช้งาน
4. ตั้งค่า Input parameters:
   - g_ServerURL: http://localhost:5000
   - g_TimeFrame: H1 (1 hour)
   - g_AutoTrade: true (เมื่อต้องการให้เทรดอัตโนมัติ)
   - g_LotSize: 0.1 (หรือตามต้องการ)
5. กด OK เพื่อรันบน Chart
```

## 📊 ระบบการวิเคราะห์

### 1. Technical Analysis (MQL5)
- **OHLC Data**: ข้อมูลเปิด-สูง-ต่ำ-ปิด
- **Murray Math**: ระดับแนวรับแนวต้าน
- **Pivot Points**: คำนวณจากค่าเมื่อวาน
- **RSI(14)**: ความแรงของแนวโน้ม
- **MACD**: ตัวชี้วัดความเร่งตัวของราคา

### 2. News Sentiment (Python)
- ดึงข้อมูลจาก ForexFactory Economic Calendar
- วิเคราะห์ impact ของข่าว (Low/Medium/High)
- สะสมข้อมูล news เพื่อส่งไป AI

### 3. Options Data (Python)
- Put/Call Ratio: สัญญาณตรงข้าม (Contrarian)
- Open Interest: แสดงถึงปริมาณการค้า
- Implied Volatility: ความผันผวนที่คาดหวัง

### 4. AI Analysis (Ollama)
- รับข้อมูลทั้งหมดจาก Python
- วิเคราะห์ตามแบบจำลอง V9.52
- ส่งกลับการตัดสินใจ (BUY/SELL/HOLD) พร้อมเหตุผล

### 5. Trading Signal (MT5)
- ลักษณะการรับสัญญาณ:
```json
{
  "action": "BUY",
  "entry": 1.0850,
  "stop_loss": 1.0800,
  "take_profit": 1.0920,
  "confidence": 75,
  "risk_reward_ratio": 2.0,
  "reasoning": "..."
}
```

## 🔄 Data Flow

```
┌─────────┐           ┌─────────┐           ┌──────────┐
│   MT5   │──HTTPS──→ │ Python  │──HTTP──→ │  Ollama  │
│  (EA)   │  JSON    │ Backend │           │   AI     │
└─────────┘           └─────────┘           └──────────┘
     ↑                     │
     │                     ├→ News Fetcher
     │                     ├→ Option Data Fetcher
     │                     └→ Signal Processor
     │
└────────────────────────────────────────────┘
        Trading Signal (JSON)
```

## 📝 ไฟล์และโฟลเดอร์

```
d:\AI EA\Ollama\
├── MQL5\
│   └── HybridEA_V1.mq5        # Main EA script
├── Python\
│   ├── server.py              # Flask backend server
│   ├── ollama_integration.py   # Ollama AI interface
│   ├── data_fetcher.py         # News & Options fetcher
│   ├── signal_processor.py     # Trading signal generator
│   ├── config.py               # Configuration
│   └── requirements.txt         # Python dependencies
├── Config\                     # (สำหรับไฟล์ config หลัก)
├── Logs\                       # Server logs
└── README.md                   # ไฟล์นี้
```

## ⚙️ Configuration

แก้ไขไฟล์ `d:\AI EA\Ollama\Python\config.py`:

```python
CONFIG = {
    # Server
    'server_host': '127.0.0.1',
    'server_port': 5000,
    
    # Ollama
    'ollama_url': 'http://localhost:11434',
    'ollama_model': 'mistral',  # ดูแบบจำลองต่าง ๆ ด้านล่าง
    
    # Trading
    'trading': {
        'default_position_size': 0.1,
        'min_confidence_threshold': 60,
        'risk_per_trade': 0.01,
    },
    
    # Technical
    'technical': {
        'murray_math_period': 20,
        'rsi_period': 14,
    }
}
```

## 🤖 Ollama Models

| Model | Size | Speed | Quality | Command |
|-------|------|-------|---------|---------|
| Mistral (Recommended) | 7B | Fast | Excellent | `ollama run mistral` |
| Neural-Chat | 7B | Fast | Good | `ollama run neural-chat` |
| Dolphin-Mixtral | 46B | Slow | Excellent | `ollama pull dolphin-mixtral` |
| OpenChat | 7B | Fast | Good | `ollama run openchat` |
| Llama2 | 7B | Fast | Good | `ollama run llama2` |

**แนะนำ**: ใช้ **Mistral** สำหรับการเริ่มต้นเนื่องจากสมดุลระหว่างความเร็วและคุณภาพ

## 🧪 การทดสอบ

### ทดสอบ Python Server
```bash
# Terminal ใน Python folder
curl http://localhost:5000/health

# ควรได้: {"status":"ok","timestamp":"..."}
```

### ทดสอบ Ollama
```bash
# PowerShell
curl http://localhost:11434/api/tags

# ควรได้: {"models":[{"name":"mistral:latest",...}]}
```

### ทดสอบการเชื่อมต่อสมบูรณ์
```bash
# MT5 → Python → Ollama test
# เปิด Expert Tab ใน MT5 และดูผลลัพธ์
```

## 🔍 Debugging

### ดูเหตุผล (Logs)
```bash
# ดูไฟล์ log
tail -f "d:\AI EA\Ollama\Logs\server.log"

# หรือ Windows PowerShell
Get-Content "d:\AI EA\Ollama\Logs\server.log" -Tail 50 -Wait
```

### Common Issues

**1. "Ollama not responding"**
```
- ตรวจสอบว่า ollama serve กำลังทำงาน
- ตรวจสอบ ollama_url ใน config.py ถูกต้อง
- พยายาม: curl http://localhost:11434/api/tags
```

**2. "Python Server ไม่เชื่อมต่อ MT5"**
```
- ตรวจสอบ firewall ไม่ขัดกั้น port 5000
- ตรวจสอบ g_ServerURL ใน EA: http://localhost:5000
- ดูไฟล์ log
```

**3. "Model ไม่พบ"**
```
- รัน: ollama pull mistral
- หรือ: ollama pull neural-chat
```

## 📈 Performance Tips

1. **ใช้ H1 (1 hour) timeframe** สำหรับการเริ่มต้น
2. **ลดความถี่ของการขอ** (g_RequestInterval) ถ้าเซิร์ฟเวอร์ช้า
3. **ใช้ Mistral model** แทน Dolphin-Mixtral (เร็วกว่า)
4. **เพิ่ม RAM** ถ้าต้องการความเร็วที่ดีขึ้น
5. **ทำให้ AI verbose = false** เพื่อลดขนาดของคำตอบ

## 📚 Resources

- [Ollama Documentation](https://ollama.ai)
- [MT5 MQL5 Documentation](https://www.mql5.com/en/docs)
- [Flask Documentation](https://flask.palletsprojects.com)
- [ForexFactory Calendar](https://www.forexfactory.com)

## ⚠️ Disclaimer

**ระบบนี้เป็นเครื่องมือช่วยในการตัดสินใจเท่านั้น ไม่ได้เป็นการให้คำแนะนำทางการเงิน**

- สูญเสียเงินในการเทรดอาจเกิดขึ้น
- ทดสอบบน Demo Account ก่อน
- ใช้จำนวนเงินที่มีความเสี่ยง
- ไม่รับรองผลกำไร

## 📞 Support & Feedback

สำหรับคำถาม หรือ feedback:
- ตรวจสอบ Logs ใน `d:\AI EA\Ollama\Logs\`
- อ่าน Configuration ใน `config.py`
- ลอง curl commands เพื่อ debug

## 📄 License

This project is provided as-is for educational and trading purposes.

---

**Version**: 1.0  
**Last Updated**: 2025-01-22  
**Author**: Hybrid EA Development Team
