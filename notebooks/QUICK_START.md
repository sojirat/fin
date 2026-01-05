# 🚀 Quick Start Guide

## 1️⃣ เปลี่ยนหุ้น (ง่ายมาก!)

### 📍 ไปที่ Cell 2 (Configuration)

```python
# เปลี่ยนตรงนี้!
TICKER = os.getenv("TICKER", "PTT").upper().strip()
```

### 📝 ตัวอย่างหุ้นยอดนิยม:

| Ticker | ชื่อบริษัท | หมวดธุรกิจ |
|--------|-----------|-----------|
| **AOT** | ท่าอากาศยานไทย | สนามบิน/ท่องเที่ยว |
| **PTT** | ปตท. | พลังงาน/น้ำมัน |
| **KBANK** | กสิกรไทย | ธนาคาร |
| **CPALL** | CP ALL | ค้าปลีก/7-11 |
| **BBL** | กรุงเทพ | ธนาคาร |
| **SCB** | ไทยพาณิชย์ | ธนาคาร |
| **ADVANC** | แอดวานซ์ อินโฟร์ | โทรคม |
| **TRUE** | ทรู | โทรคม |
| **DELTA** | เดลต้า อิเล็กทรอนิกส์ | อิเล็กทรอนิกส์ |
| **GULF** | กัลฟ์ เอนเนอร์จี | พลังงาน |

---

## 2️⃣ เลือก Mode

### Mode A: เปรียบเทียบหลาย Prompts (แนะนำสำหรับการเรียน)

```python
COMPARE_PROMPTS = True
```

**จะได้:**
- ✅ ผลลัพธ์จาก 4 prompts
- ✅ แผนภูมิเปรียบเทียบ
- ✅ ตาราง ranking
- ✅ ไฟล์ CSV แยกตาม prompt

**เวลา:** ~4x ของ Mode B

---

### Mode B: ใช้ Prompt เดียว (เร็ว)

```python
COMPARE_PROMPTS = False
```

**จะได้:**
- ✅ ใช้แค่ v2-strict
- ✅ เร็วกว่า
- ✅ เหมาะสำหรับการใช้งานจริง

**เวลา:** ~5-10 นาที (ขึ้นกับจำนวนข่าว)

---

## 3️⃣ Run Notebook

### วิธีที่ 1: Run All
```
Cell → Run All
```

### วิธีที่ 2: Run ทีละ Cell (แนะนำ)
1. Run cells 0-4 (Setup + Data Collection)
2. ดูข่าวที่ได้มา
3. Run cells 5-8 (LLM Analysis)
4. ดูผลลัพธ์และแผนภูมิ

---

## 4️⃣ ดูผลลัพธ์

### 📊 ถ้า COMPARE_PROMPTS = True

#### แผนภูมิที่ได้:
1. **Avg Rubric Score by Prompt** → prompt ไหนได้คะแนนสูงสุด
2. **Sentiment Distribution** → prompt ไหนให้ bullish/neutral/bearish มากแค่ไหน
3. **Risk Flags Count** → prompt ไหนมี error น้อยสุด
4. **Avg Sentiment Score** → prompt ไหน positive/negative มากสุด

#### ตารางที่ได้:
```
🏆 RANKING BY RUBRIC SCORE:
               prompt  avg_rubric_score  pct_ok_status  n_flags
  v3-thai-optimized              19.85          100.0        0  ⭐
          v2-strict              19.20           98.5        2  ✅
  v4-chain-of-thought            18.90           97.0        3  ✅
            v1-basic             15.30           85.0       18  ❌
```

#### Files ที่ได้:
```
data/results/
├── PTT_sentiment_v1-basic.csv
├── PTT_sentiment_v2-strict.csv
├── PTT_sentiment_v3-thai-optimized.csv
├── PTT_sentiment_v4-chain-of-thought.csv
├── PTT_sentiment_all.csv
├── PTT_sentiment_scored.csv
└── PTT_prompt_comparison.csv  ← สำคัญ!
```

---

### 📈 ถ้า COMPARE_PROMPTS = False

#### แผนภูมิที่ได้:
1. Sentiment Counts
2. Score Distribution
3. Score Over Headlines

#### Files ที่ได้:
```
data/results/
├── PTT_sentiment_all.csv
└── PTT_sentiment_scored.csv
```

---

## 5️⃣ อ่านผลลัพธ์

### ดูไฟล์ CSV:

```python
# ดู comparison (ถ้ามี)
df = pd.read_csv("data/results/PTT_prompt_comparison.csv")
print(df)

# ดู sentiment results
df = pd.read_csv("data/results/PTT_sentiment_all.csv")
print(df[["title", "sentiment", "score", "reason", "prompt_version"]].head(10))
```

---

## 🎯 เคล็ดลับการใช้งาน

### Tip 1: เริ่มด้วย COMPARE_PROMPTS = True
- เพื่อดูว่า prompt ไหนเหมาะกับหุ้นที่เราสนใจ
- เรียนรู้ความแตกต่างระหว่าง prompts

### Tip 2: หลังจากรู้ว่า prompt ไหนดี
- เปลี่ยนเป็น COMPARE_PROMPTS = False
- แก้ code ให้ใช้ prompt ที่ดีที่สุด

### Tip 3: ทดสอบหลายหุ้น
- หุ้นต่างหมวด อาจเหมาะกับ prompt ต่างกัน
- Energy (PTT, GULF) vs Banking (KBANK, BBL) vs Retail (CPALL)

### Tip 4: ดูตัวอย่างข่าวที่ LLM วิเคราะห์ผิด
```python
df = pd.read_csv("data/results/PTT_sentiment_all.csv")

# ดูข่าวที่มี risk flags
df_flags = df[df["risk_flags"] != "[]"]
print(df_flags[["title", "sentiment", "risk_flags", "prompt_version"]])
```

---

## ❓ FAQ

### Q: ใช้เวลานานไหม?
- Mode A (COMPARE_PROMPTS=True): ~15-30 นาที (4 prompts)
- Mode B (COMPARE_PROMPTS=False): ~5-10 นาที (1 prompt)
- ขึ้นกับจำนวนข่าวและความเร็ว Ollama

### Q: ข่าวไทยควรใช้ prompt ไหน?
- **v3-thai-optimized** (ดีที่สุด)

### Q: ข่าวอังกฤษควรใช้ prompt ไหน?
- **v2-strict**

### Q: ทำไม v1-basic ได้คะแนนต่ำ?
- ไม่มี constraints
- LLM อาจ hallucinate
- ใช้สำหรับเปรียบเทียบเท่านั้น

### Q: ถ้าได้ข่าวน้อยกว่า 30 headlines?
- ปรับ MIN_HEADLINES ให้ต่ำลง
- หรือลองเปลี่ยนหุ้นเป็นตัวที่มีข่าวมากกว่า

---

## 📚 เอกสารเพิ่มเติม

1. **CHANGES_SUMMARY.md** - สรุปการเปลี่ยนแปลงทั้งหมด
2. **PROMPT_EXAMPLES.md** - ตัวอย่างผลลัพธ์จาก 4 prompts
3. **Notebook cells** - คำอธิบายใน markdown cells

---

## 🎓 สิ่งที่จะได้เรียนรู้

หลังจาก run notebook นี้:

✅ เข้าใจความแตกต่างระหว่าง prompts ที่ดีและไม่ดี
✅ รู้วิธีเลือก prompt ให้เหมาะกับงาน
✅ เห็นความสำคัญของ constraints และ guardrails
✅ รู้วิธีประเมินคุณภาพ LLM output
✅ เข้าใจ sentiment analysis ในตลาดหุ้น
✅ สามารถใช้ LLM วิเคราะห์ข่าวการเงินได้

---

## ⚠️ Governance Reminder

- ผลลัพธ์จาก notebook นี้ **ไม่ใช่คำแนะนำลงทุน**
- ใช้เพื่อการศึกษาเท่านั้น
- ห้ามใช้เป็นเหตุผลเดียวในการตัดสินใจซื้อ/ขาย
- LLM อาจทำผิดพลาดได้

---

**Happy Learning! 🚀**
