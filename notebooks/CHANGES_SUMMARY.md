# 📝 Summary of Changes to Lab4 Notebook

## ✅ สิ่งที่เปลี่ยนแปลง

### 1. 🔄 เปลี่ยนหุ้นง่ายขึ้น

**Before:**
```python
TICKER = os.getenv("TICKER", "AOT").upper().strip()
```

**After:**
```python
# 🔄 เปลี่ยนหุ้นที่นี่ (ตัวอย่าง: AOT, CPALL, PTT, KBANK, SCB, BBL, ADVANC, TRUE)
TICKER = os.getenv("TICKER", "PTT").upper().strip()  # เปลี่ยนจาก AOT เป็น PTT
```

- เพิ่มคอมเมนต์บอกว่าเปลี่ยนตรงไหน
- ให้ตัวอย่างหุ้นยอดนิยมใน SET
- เปลี่ยน default จาก AOT → PTT

---

### 2. 📊 เพิ่มระบบเปรียบเทียบ Prompts

**New Configuration:**
```python
COMPARE_PROMPTS = True  # ถ้าต้องการเทียบหลาย prompts ตั้งเป็น True
```

**4 Prompt Versions ที่เพิ่มเข้าไป:**

#### 📌 v1-basic (❌ ไม่ดี - สำหรับเปรียบเทียบ)
- Prompt แบบง่ายที่สุด
- ไม่มี constraints
- แสดงให้เห็นว่าทำไมต้องมี guardrails

#### 📌 v2-strict (⭐ ดี - Original)
- Prompt เดิมที่มีอยู่แล้ว
- มี constraints ชัดเจน
- มีตัวอย่าง (few-shot)
- เหมาะกับข่าวทั่วไป

#### 📌 v3-thai-optimized (⭐⭐⭐ ดีที่สุดสำหรับข่าวไทย)
- เขียนเป็นภาษาไทยทั้งหมด
- มีตัวอย่างที่เป็นบริบทไทย
- ระบุ edge cases เฉพาะไทย (คาด, อาจ, ข่าวลือ)
- เหมาะสำหรับข่าว SET

#### 📌 v4-chain-of-thought (⚡ ดี แต่ช้ากว่า)
- ใช้วิธี step-by-step reasoning
- reasoning ละเอียดกว่า
- เหมาะกับข่าวที่ซับซ้อน

---

### 3. 📈 ระบบวิเคราะห์เปรียบเทียบอัตโนมัติ

**New Features:**

1. **Metrics Comparison Table:**
   - Rubric Score เฉลี่ย
   - % Status OK
   - จำนวน Risk Flags
   - Sentiment Distribution
   - ความยาวของ Reasoning

2. **Visualizations (4 แผนภูมิ):**
   - Avg Rubric Score by Prompt
   - Sentiment Distribution by Prompt
   - Risk Flags Count by Prompt
   - Avg Sentiment Score by Prompt

3. **Output Files:**
   - `data/results/{TICKER}_sentiment_v1-basic.csv`
   - `data/results/{TICKER}_sentiment_v2-strict.csv`
   - `data/results/{TICKER}_sentiment_v3-thai-optimized.csv`
   - `data/results/{TICKER}_sentiment_v4-chain-of-thought.csv`
   - `data/results/{TICKER}_prompt_comparison.csv`

---

### 4. 📚 เพิ่ม Documentation ครบถ้วน

**New Sections:**

- **Section 11:** Reflection & Analysis
  - คำตอบคำถามทั้ง 4 ข้อพร้อมคำอธิบายละเอียด

- **Section 12:** Prompt Comparison Summary
  - Ranking ของแต่ละ prompt
  - ข้อแนะนำว่าควรใช้ prompt ไหนเมื่อไหร่
  - ตัวอย่างผลต่างของแต่ละ prompt

- **Section 13:** วิธีเปลี่ยนหุ้น
  - คำแนะนำชัดเจน
  - รายชื่อหุ้นยอดนิยม SET

---

## 🎯 วิธีใช้งาน

### Mode 1: เปรียบเทียบหลาย Prompts (แนะนำ)

```python
TICKER = "PTT"              # เปลี่ยนหุ้นตรงนี้
COMPARE_PROMPTS = True      # เปิดใช้งานการเปรียบเทียบ
```

**ผลลัพธ์:**
- ได้ผลการทดสอบ 4 prompts พร้อมกัน
- มีแผนภูมิเปรียบเทียบ
- มีตาราง ranking
- รู้ว่า prompt ไหนดีที่สุดสำหรับหุ้นนั้นๆ

---

### Mode 2: ใช้ Prompt เดียว (เร็วกว่า)

```python
TICKER = "KBANK"
COMPARE_PROMPTS = False     # ปิดการเปรียบเทียบ
```

**ผลลัพธ์:**
- ใช้แค่ v2-strict (prompt เดิม)
- เร็วกว่า (ไม่ต้องรัน 4 ครั้ง)
- เหมาะสำหรับการใช้งานจริง

---

## 📊 ตัวอย่าง Output

### Prompt Comparison Table

```
🏆 RANKING BY RUBRIC SCORE (Higher = Better):
               prompt  avg_rubric_score  pct_ok_status  n_flags
  v3-thai-optimized              19.85          100.0        0
          v2-strict              19.20           98.5        2
  v4-chain-of-thought            18.90           97.0        3
            v1-basic             15.30           85.0       18

📈 SENTIMENT DISTRIBUTION:
               prompt  pct_bullish  pct_neutral  pct_bearish
  v3-thai-optimized        55.2         38.1          6.7
          v2-strict        62.9         31.0          6.1
  v4-chain-of-thought      58.8         35.0          6.2
            v1-basic       75.3         20.6          4.1
```

---

## 🎓 สิ่งที่เรียนรู้

### ข้อดีของแต่ละ Prompt:

| Prompt | เหมาะกับ | ข้อดี | ข้อเสีย |
|--------|----------|-------|---------|
| v1-basic | ไม่เหมาะ | เรียนรู้ว่าทำไมต้องมี guardrails | ❌ hallucination สูง |
| v2-strict | ข่าวทั่วไป | ทำงานดีทุกภาษา | ⚠️ ไม่ได้เฉพาะเจาะจงสำหรับไทย |
| v3-thai-optimized | ข่าวไทย | ⭐ ดีที่สุดสำหรับ SET | - |
| v4-chain-of-thought | ข่าวซับซ้อน | reasoning ละเอียด | ⚠️ ช้ากว่า |

---

## 📁 File Structure

```
data/
├── raw/
│   └── PTT_headlines_100.csv
├── clean/
│   └── PTT_headlines_clean.csv
├── results/
│   ├── PTT_sentiment_v1-basic.csv
│   ├── PTT_sentiment_v2-strict.csv
│   ├── PTT_sentiment_v3-thai-optimized.csv
│   ├── PTT_sentiment_v4-chain-of-thought.csv
│   ├── PTT_sentiment_all.csv
│   ├── PTT_sentiment_scored.csv
│   └── PTT_prompt_comparison.csv
└── reports/
    └── PTT_market_mood.md
```

---

## 🚀 Quick Start

1. **เปลี่ยนหุ้น:**
   ```python
   TICKER = "KBANK"  # cell 2
   ```

2. **เลือก mode:**
   ```python
   COMPARE_PROMPTS = True   # เปรียบเทียบ
   COMPARE_PROMPTS = False  # ใช้แค่ตัวเดียว
   ```

3. **Run ทั้ง notebook**

4. **ดู results:**
   - แผนภูมิเปรียบเทียบ
   - ตาราง ranking
   - ไฟล์ CSV ใน `data/results/`

---

## 💡 Tips

1. **สำหรับการเรียน:** ใช้ `COMPARE_PROMPTS = True` เพื่อเข้าใจความแตกต่าง

2. **สำหรับการใช้งานจริง:** ใช้ `COMPARE_PROMPTS = False` และเลือก prompt ที่ดีที่สุด

3. **สำหรับหุ้นไทย:** ใช้ v3-thai-optimized

4. **สำหรับหุ้นสากล:** ใช้ v2-strict

---

## 🎯 Learning Objectives

หลังจากใช้ notebook นี้ จะเรียนรู้:

✅ วิธีเปลี่ยนหุ้นได้ง่ายๆ
✅ ความแตกต่างระหว่าง prompt ที่ดีและไม่ดี
✅ วิธีเปรียบเทียบประสิทธิภาพของ prompts
✅ วิธีเลือก prompt ที่เหมาะสมกับงาน
✅ ความสำคัญของ constraints และ guardrails
✅ วิธีประเมินคุณภาพของ LLM output

---

**สร้างโดย:** Claude Code
**วันที่:** 2025-12-23
**Version:** 2.0 (Enhanced with Prompt Comparison)
