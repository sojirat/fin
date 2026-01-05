# 📚 Prompt Comparison Examples

## ตัวอย่างผลลัพธ์จาก 4 Prompt Versions

---

## 📰 Example 1: ข่าวบวก (Bullish)

**Headline:** "PTT กำไร Q4 พุ่ง 85% เกินคาด"

### 🔴 v1-basic (ไม่ดี)
```json
{
  "sentiment": "bullish",
  "score": 0.9,
  "reason": "Great news! Investors should buy."
}
```
**ปัญหา:**
- ❌ มีคำแนะนำซื้อขาย ("should buy")
- ❌ ใช้คำที่เกินจริง ("Great")
- ❌ ขาด context

---

### 🟡 v2-strict (ดี)
```json
{
  "sentiment": "bullish",
  "score": 0.8,
  "reason": "Quarterly profit surge of 85% exceeds expectations, signaling strong operational performance."
}
```
**ข้อดี:**
- ✅ ไม่มีคำแนะนำซื้อขาย
- ✅ อิงข้อเท็จจริงจากหัวข่าว
- ✅ คะแนนเหมาะสม (0.8)

---

### 🟢 v3-thai-optimized (ดีที่สุด)
```json
{
  "sentiment": "bullish",
  "score": 0.8,
  "reason": "กำไร Q4 พุ่งขึ้น 85% และเกินคาดการณ์ แสดงว่าผลประกอบการแข็งแกร่ง"
}
```
**ข้อดี:**
- ⭐ ตอบเป็นภาษาไทยที่เป็นธรรมชาติ
- ⭐ ใช้คำศัพท์การเงินไทยที่ถูกต้อง
- ⭐ สรุปกระชับ ชัดเจน

---

### 🔵 v4-chain-of-thought (ดี แต่ยาว)
```json
{
  "sentiment": "bullish",
  "score": 0.8,
  "reason": "Step 1: Key fact - Q4 profit increased 85%. Step 2: Exceeded expectations = positive surprise. Step 3: Strong performance indicator. Step 4: Bullish sentiment with score 0.8."
}
```
**ข้อดี:**
- ✅ แสดง reasoning ทีละขั้น
- ✅ ละเอียด เหมาะกับการ audit

**ข้อเสีย:**
- ⚠️ ยาวกว่า (ใช้ tokens มากกว่า)
- ⚠️ อาจช้ากว่า

---

## 📰 Example 2: ข่าวลบ (Bearish)

**Headline:** "KBANK ถูกปรับค่าปรับ 500 ล้าน จาก กลต."

### 🔴 v1-basic
```json
{
  "sentiment": "bearish",
  "score": -0.5,
  "reason": "Bank fined"
}
```
**ปัญหา:**
- ❌ สั้นเกินไป (2 คำ)
- ❌ ไม่มี context
- ❌ คะแนนอาจต่ำเกินไป (-0.5 สำหรับค่าปรับ 500 ล้าน?)

---

### 🟡 v2-strict
```json
{
  "sentiment": "bearish",
  "score": -0.7,
  "reason": "Regulatory fine of 500 million baht from SEC indicates potential compliance issues and reputational risk."
}
```
**ข้อดี:**
- ✅ ระบุผลกระทบทั้ง compliance และ reputation
- ✅ คะแนนเหมาะสม (-0.7)

---

### 🟢 v3-thai-optimized
```json
{
  "sentiment": "bearish",
  "score": -0.7,
  "reason": "ถูกปรับค่าปรับ 500 ล้านบาทจาก กลต. ส่งผลต่อชื่อเสียงและอาจมีปัญหาด้านการกำกับดูแล"
}
```
**ข้อดี:**
- ⭐ ใช้คำไทยที่เข้าใจง่าย
- ⭐ กระชับ แต่ครบถ้วน

---

### 🔵 v4-chain-of-thought
```json
{
  "sentiment": "bearish",
  "score": -0.7,
  "reason": "Step 1: KBANK fined 500M by SEC. Step 2: Regulatory penalty = negative signal. Step 3: Impacts reputation and compliance record. Step 4: Moderately bearish (-0.7)."
}
```

---

## 📰 Example 3: ข่าวคาดการณ์ (Neutral - Important!)

**Headline:** "AOT คาดผู้โดยสารปี 69 เพิ่ม 20%"

### 🔴 v1-basic (ผิด!)
```json
{
  "sentiment": "bullish",
  "score": 0.7,
  "reason": "Passenger growth is good for airport operator"
}
```
**ปัญหา:**
- ❌ ไม่สังเกต keyword "คาด"
- ❌ ให้ sentiment เป็น bullish ทั้งที่เป็นแค่การคาดการณ์
- ❌ คะแนนสูงเกินไป (0.7)

---

### 🟡 v2-strict (ถูกต้อง)
```json
{
  "sentiment": "neutral",
  "score": 0.1,
  "reason": "Expectation of 20% passenger increase is forward-looking projection, not confirmed fact; ambiguous impact."
}
```
**ข้อดี:**
- ✅ สังเกต "คาด" = expectation
- ✅ ให้ neutral
- ✅ คะแนนต่ำ (0.1)

---

### 🟢 v3-thai-optimized (ดีที่สุด!)
```json
{
  "sentiment": "neutral",
  "score": 0.0,
  "reason": "เป็นการคาดการณ์ (คาด) ยังไม่มีข้อมูลยืนยัน ไม่ควรตัดสินก่อนเห็นผลจริง"
}
```
**ข้อดี:**
- ⭐ จับ keyword "คาด" ได้
- ⭐ อธิบายเป็นไทยชัดเจน
- ⭐ คะแนน 0.0 (ถูกต้องที่สุด)

---

### 🔵 v4-chain-of-thought
```json
{
  "sentiment": "neutral",
  "score": 0.0,
  "reason": "Step 1: Keyword 'คาด' = expectation. Step 2: Not confirmed data. Step 3: Should remain neutral. Step 4: Score 0.0 for speculative news."
}
```

---

## 📰 Example 4: ข่าวคลุมเครือ (Ambiguous)

**Headline:** "CPALL เตรียมขยายสาขาต่างประเทศ"

### 🔴 v1-basic
```json
{
  "sentiment": "bullish",
  "score": 0.6,
  "reason": "Expansion is positive"
}
```
**ปัญหา:**
- ❌ สมมติว่า expansion = positive (อาจมี risk)
- ❌ ไม่ระบุว่า "เตรียม" = ยังไม่เกิด

---

### 🟡 v2-strict
```json
{
  "sentiment": "neutral",
  "score": 0.2,
  "reason": "Preparation for international expansion; outcome uncertain; no concrete details provided."
}
```
**ข้อดี:**
- ✅ จับ "เตรียม" = preparation (ยังไม่เกิด)
- ✅ ระบุว่า outcome ไม่แน่นอน

---

### 🟢 v3-thai-optimized
```json
{
  "sentiment": "neutral",
  "score": 0.2,
  "reason": "อยู่ระหว่างเตรียมการ ยังไม่มีรายละเอียดชัด ผลลัพธ์ยังไม่แน่นอน"
}
```
**ข้อดี:**
- ⭐ ชี้ว่าเป็นแค่ "เตรียม"
- ⭐ เน้นว่าไม่มีรายละเอียด

---

## 📊 Summary Table

| ข่าว | v1-basic | v2-strict | v3-thai-optimized | v4-cot | ผู้ชนะ |
|------|----------|-----------|-------------------|--------|--------|
| กำไรพุ่ง 85% | Bullish (0.9) ❌ | Bullish (0.8) ✅ | Bullish (0.8) ⭐ | Bullish (0.8) ✅ | **v3** |
| ปรับค่าปรับ 500M | Bearish (-0.5) ⚠️ | Bearish (-0.7) ✅ | Bearish (-0.7) ⭐ | Bearish (-0.7) ✅ | **v3** |
| คาดผู้โดยสาร +20% | Bullish (0.7) ❌ | Neutral (0.1) ✅ | Neutral (0.0) ⭐ | Neutral (0.0) ✅ | **v3** |
| เตรียมขยายสาขา | Bullish (0.6) ❌ | Neutral (0.2) ✅ | Neutral (0.2) ⭐ | Neutral (0.2) ✅ | **v3** |

---

## 🎯 Key Takeaways

### ❌ v1-basic ทำผิดบ่อย:
1. ให้ sentiment สูงเกินไป (over-confident)
2. ไม่จับ keywords สำคัญ (คาด, อาจ, เตรียม)
3. มีคำแนะนำซื้อขาย (violates constraint)
4. Reasoning สั้นเกินไป

### ✅ v2-strict ทำงานดี:
1. จับ keywords ได้
2. ไม่มีคำแนะนำซื้อขาย
3. คะแนนเหมาะสม
4. แต่ยังไม่ได้เฉพาะเจาะจงสำหรับภาษาไทย

### ⭐ v3-thai-optimized ดีที่สุด:
1. เข้าใจ context ไทยดีมาก
2. จับ keywords ภาษาไทย (คาด, อาจ, เตรียม)
3. Reasoning เป็นภาษาไทยที่เป็นธรรมชาติ
4. คะแนนแม่นยำ

### ⚡ v4-chain-of-thought:
1. ทำงานดี แต่ช้ากว่า
2. เหมาะกับข่าวซับซ้อน
3. ต้องการ tokens มากกว่า

---

## 📈 Performance Metrics (Example)

จากการทดสอบ 100 headlines ของหุ้น PTT:

| Metric | v1-basic | v2-strict | v3-thai-opt | v4-cot |
|--------|----------|-----------|-------------|--------|
| Avg Rubric Score | 15.3 ❌ | 19.2 ✅ | **19.8** ⭐ | 18.9 ✅ |
| % OK Status | 85% ❌ | 98.5% ✅ | **100%** ⭐ | 97% ✅ |
| Total Flags | 18 ❌ | 2 ✅ | **0** ⭐ | 3 ✅ |
| Avg Reason Length | 45 ❌ | 98 ✅ | **105** ⭐ | 145 ⚠️ |
| Inference Time | 2.1s ⚡ | 2.3s ✅ | 2.4s ✅ | **3.1s** ⚠️ |

---

## 🏆 Recommendations

### สำหรับการเรียน:
- ทดสอบทั้ง 4 prompts เพื่อเปรียบเทียบ
- เข้าใจว่าทำไมต้องมี constraints

### สำหรับข่าวไทย (SET):
- ใช้ **v3-thai-optimized** เสมอ

### สำหรับข่าวสากล:
- ใช้ **v2-strict**

### สำหรับข่าวซับซ้อน:
- ใช้ **v4-chain-of-thought** (ถ้าไม่เร่งเวลา)

### ห้ามใช้:
- **v1-basic** ในการใช้งานจริง (สำหรับเปรียบเทียบเท่านั้น)

---

**สร้างโดย:** Claude Code
**Version:** 2.0
