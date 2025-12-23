# 📑 Hybrid EA System - Documentation Index

คู่มือการนำทางไปยังเอกสารทั้งหมด

---

## 🎯 เริ่มต้นที่นี่

### 👤 ผู้ใช้ใหม่ - เริ่มต้นใน 15 นาที
1. **[QUICKSTART.md](QUICKSTART.md)** ⭐
   - เริ่มต้นอย่างรวดเร็ว (Step-by-step)
   - ติดตั้งทั้งระบบใน 15 นาที
   - ทดสอบการเชื่อมต่อ
   - เหมาะสำหรับ: ผู้เริ่มต้น, ผู้จะใช้งานครั้งแรก

### 📚 เอกสารหลัก - เข้าใจระบบอย่างสมบูรณ์
1. **[README.md](README.md)** 📘
   - เอกสารที่สมบูรณ์ที่สุด
   - ข้อมูลทั้งหมดที่ต้องรู้
   - Troubleshooting guide
   - Performance tips

### 🏗️ นักพัฒนา - เข้าใจโครงสร้าง
1. **[ARCHITECTURE.md](ARCHITECTURE.md)** 📐
   - Data flow diagram
   - Component details
   - API endpoints
   - System interactions
   - Debugging tips

### ✅ ตรวจสอบและติดตั้ง
1. **[INSTALLATION_CHECKLIST.md](INSTALLATION_CHECKLIST.md)** ✓
   - Checklist ก่อนติดตั้ง
   - Health checks
   - Verification steps
   - Troubleshooting checklist

---

## 📁 ไฟล์เอกสาร (โดยวัตถุประสงค์)

### ⚡ การเริ่มต้นใช้งาน
| ไฟล์ | คำอธิบาย | เวลา |
|-----|---------|------|
| [QUICKSTART.md](QUICKSTART.md) | Quick start guide | 15 min |
| [start_system.bat](start_system.bat) | Launcher script | Click |
| [setup.bat](setup.bat) | Auto setup script | 10 min |

### 📖 เรียนรู้เพิ่มเติม
| ไฟล์ | คำอธิบาย | สำหรับ |
|-----|---------|--------|
| [README.md](README.md) | เอกสารเต็มรูปแบบ | ทุกคน |
| [ARCHITECTURE.md](ARCHITECTURE.md) | โครงสร้างระบบ | นักพัฒนา |
| [VERSION.md](VERSION.md) | ข้อมูล version | ผู้ดูแลระบบ |
| [SYSTEM_SUMMARY.md](SYSTEM_SUMMARY.md) | สรุประบบ | ทุกคน |

### ⚙️ การตั้งค่า
| ไฟล์ | คำอธิบาย | ความยากง่าย |
|-----|---------|-----------|
| [Python/config.py](Python/config.py) | Configuration หลัก | Easy |
| [Config/ADVANCED_CONFIG.md](Config/ADVANCED_CONFIG.md) | Advanced settings | Hard |

### ✓ การตรวจสอบ
| ไฟล์ | คำอธิบาย | ขั้นตอน |
|-----|---------|---------|
| [INSTALLATION_CHECKLIST.md](INSTALLATION_CHECKLIST.md) | Installation checklist | ก่อนเริ่ม |

---

## 📚 เอกสารตามชนิด

### 📋 Documentation Files
```
README.md                      ← เอกสารหลัก (ต้องอ่าน!)
QUICKSTART.md                  ← เริ่มต้นรวดเร็ว
ARCHITECTURE.md                ← รายละเอียดเทคนิค
INSTALLATION_CHECKLIST.md      ← Checklist การติดตั้ง
VERSION.md                     ← ข้อมูลเวอร์ชัน
SYSTEM_SUMMARY.md              ← สรุประบบ
INDEX.md                       ← ไฟล์นี้
```

### 💻 Source Code Files
```
MQL5/
├── HybridEA_V1.mq5           ← EA หลัก (MT5)

Python/
├── server.py                 ← Backend server
├── ollama_integration.py      ← AI integration
├── data_fetcher.py           ← Data collection
├── signal_processor.py        ← Signal processing
├── config.py                 ← Configuration
└── requirements.txt          ← Dependencies
```

### 🔧 Configuration Files
```
Config/
└── ADVANCED_CONFIG.md        ← Advanced settings examples
```

### 📊 Data Files
```
Logs/
└── server.log                ← Application logs (auto-generated)
```

### 🚀 Automation Scripts
```
start_system.bat              ← Launcher with menu
setup.bat                     ← Auto setup
```

---

## 🔍 ค้นหาตามหัวข้อ

### 🎯 "ฉันต้องการเริ่มต้นโดยเร็ว"
→ อ่าน [QUICKSTART.md](QUICKSTART.md)

### 📖 "ฉันต้องการเข้าใจระบบทั้งหมด"
→ อ่าน [README.md](README.md) แล้ว [ARCHITECTURE.md](ARCHITECTURE.md)

### 🛠️ "ฉันต้องการติดตั้ง & ตรวจสอบ"
→ ปฏิบัติตาม [INSTALLATION_CHECKLIST.md](INSTALLATION_CHECKLIST.md)

### ⚙️ "ฉันต้องการตั้งค่า advanced"
→ อ่าน [Config/ADVANCED_CONFIG.md](Config/ADVANCED_CONFIG.md)

### 🐛 "มีข้อผิดพลาด ฉันจะแก้ไขได้อย่างไร"
→ ดู README.md → Troubleshooting section

### 📚 "ฉันต้องการเข้าใจ data flow"
→ อ่าน [ARCHITECTURE.md](ARCHITECTURE.md) → Data Flow section

### 🤖 "ฉันจะใช้ Ollama ได้อย่างไร"
→ ดู [QUICKSTART.md](QUICKSTART.md) → Step 2

### 📊 "ฉันอยากรู้ API endpoints"
→ ดู [ARCHITECTURE.md](ARCHITECTURE.md) → API Endpoints section

---

## 📋 Reading Path ตามระดับความสำเร็จ

### 🟢 ผู้เริ่มต้น (Beginner)
```
1. QUICKSTART.md              (15 นาที)
2. README.md                  (30 นาที)
3. ติดตั้งและลองใช้งาน
4. TROUBLESHOOTING (ถ้าจำเป็น)
```

### 🟡 ผู้ใช้ระดับกลาง (Intermediate)
```
1. QUICKSTART.md              (15 นาที)
2. ARCHITECTURE.md            (30 นาที)
3. Config/ADVANCED_CONFIG.md  (20 นาที)
4. Customize และ optimize
```

### 🔴 ผู้เชี่ยวชาญ/นักพัฒนา (Advanced)
```
1. ARCHITECTURE.md            (สำคัญ)
2. Source code                (Python + MQL5)
3. Config/ADVANCED_CONFIG.md  (20 นาที)
4. Extend และ develop
```

---

## 🆘 Quick Troubleshooting

### ❓ "Where do I find..."

**เอกสารทั่วไป?**
→ README.md หรือ SYSTEM_SUMMARY.md

**วิธีการติดตั้ง?**
→ QUICKSTART.md

**ข้อมูลเวอร์ชัน?**
→ VERSION.md

**โครงสร้างระบบ?**
→ ARCHITECTURE.md

**API endpoints?**
→ ARCHITECTURE.md → API Endpoints

**Configuration options?**
→ Python/config.py หรือ Config/ADVANCED_CONFIG.md

**Troubleshooting?**
→ README.md → Troubleshooting section

**ข้อมูลการตรวจสอบ?**
→ INSTALLATION_CHECKLIST.md

---

## 📌 Important Links

### Official Resources
- [Ollama](https://ollama.ai)
- [MetaTrader 5](https://www.metatrader5.com)
- [Flask](https://flask.palletsprojects.com)
- [Python](https://www.python.org)

### Data Sources
- [ForexFactory Calendar](https://www.forexfactory.com)
- [Investing.com](https://www.investing.com)
- [NewsAPI](https://newsapi.org)

---

## 📞 Documentation Support

### ต้องการความช่วยเหลือ?

1. **ตรวจสอบเอกสาร**
   - อ่าน README.md อย่างละเอียด
   - ค้นหากระบวนการของคุณใน index นี้

2. **ตรวจสอบเอกสารที่เกี่ยวข้อง**
   - ดู INSTALLATION_CHECKLIST.md
   - อ่าน Troubleshooting ใน README.md

3. **ตรวจสอบไฟล์ log**
   - `d:\AI EA\Ollama\Logs\server.log`
   - สามารถบอกให้รู้ว่าปัญหาคืออะไร

4. **ทดสอบแต่ละส่วน**
   - ตามวิธี Testing ใน QUICKSTART.md
   - ใช้ curl command ในเอกสาร

---

## 🎯 Next Steps

### อยากเริ่มต้นทันที?
→ ไปที่ [QUICKSTART.md](QUICKSTART.md)

### อยากเข้าใจระบบก่อน?
→ ไปที่ [ARCHITECTURE.md](ARCHITECTURE.md)

### อยากติดตั้งทั้งหมด?
→ ปฏิบัติตาม [INSTALLATION_CHECKLIST.md](INSTALLATION_CHECKLIST.md)

### มีปัญหา?
→ ดู README.md → Troubleshooting section

---

## 📊 Documentation Map

```
START HERE
    ↓
QUICKSTART.md (15 min)
    ↓
    ├─→ Install & Test
    │       ↓
    │   README.md
    │       ↓
    │   Ready to Trade!
    │
    └─→ Learn More
            ↓
        ARCHITECTURE.md
            ↓
        Config/ADVANCED_CONFIG.md
            ↓
        Customize System
```

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-22  
**Status**: ✅ Complete

สำหรับคำถามหรือความช่วยเหลือ โปรดอ่านเอกสารที่เกี่ยวข้อง หรือ
ดูไฟล์ log ที่ `d:\AI EA\Ollama\Logs\server.log`

🚀 **เตรียมพร้อมเริ่มต้นเทรด!**
