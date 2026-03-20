# 🧠 Behavioral Anomaly & Early Distress Detection

## 📌 Overview

This project implements a **rule-based anomaly detection system** to identify early signs of distress in students using structured daily behavioral data.

The system analyzes historical trends and generates:

* 📄 **alert_feed.json** → machine-readable alerts
* 🌐 **alert_digest.html** → counsellor-friendly report

---

## 🎯 Problem Statement

The existing Sentio Mind pipeline generates behavioral scores but **does not proactively alert** when a student shows signs of distress.

This project adds an **alerting layer** that:

* Builds a **personal baseline**
* Detects **significant deviations**
* Flags potential **mental health risks early**

---

## 📥 Input Data

### Expected Format

A folder `sample_data/` containing JSON files (one per day):

```json
{
  "date": "YYYY-MM-DD",
  "wellbeing_score": 0-100,
  "social_engagement": 0-100,
  "eye_contact": 0.0-1.0,
  "energy": 0-100,
  "person_detected": true/false
}
```

---

## ⚠️ Note on Dataset

The provided input contained **images and video files instead of structured JSON data**.

Since the assignment specifies:

> *"no new video processing required"*

A **simulated dataset** was created to match the expected Sentio Mind output format.
This ensures:

* ✅ Compatibility with the pipeline
* ✅ No modification to upstream systems
* ✅ Focus on anomaly detection logic

---

## 🧠 Baseline Computation

* First **3 days** are used as baseline
* If fewer than 3 days → use all available data
* Standard deviation rule:

  * If `std > 15` → increase drop threshold by **50%**

---

## 🚨 Anomaly Detection Rules

### 1. SUDDEN_DROP

* Wellbeing drops ≥ 20 points vs baseline

### 2. SUSTAINED_LOW

* Wellbeing < 45 for 3+ consecutive days

### 3. SOCIAL_WITHDRAWAL

* Social engagement drops ≥ 25 points
* AND eye contact is low

### 4. HYPERACTIVITY_SPIKE

* Energy ≥ 40 points above baseline

### 5. REGRESSION

* Improvement for 3+ days followed by sharp drop (>15)

### 6. GAZE_AVOIDANCE

* Zero eye contact for 3+ consecutive days

### 7. ABSENCE_FLAG

* Person not detected for 2+ consecutive days

---

## ⚙️ How It Works

### Pipeline:

```
load_data → compute_baseline → detect_anomalies → generate_outputs
```

---

## ▶️ How to Run

```bash
python solution.py
```

---

## 📤 Outputs

### 1. alert_feed.json

Machine-readable alert list:

```json
[
  {
    "type": "SUDDEN_DROP",
    "date": "2026-03-04",
    "severity": "HIGH",
    "message": "Wellbeing dropped sharply"
  }
]
```

---

### 2. alert_digest.html

* Counsellor-friendly report
* Works **offline**
* Includes:

  * Alert table
  * Severity highlighting

---

## 📁 Project Structure

```
.
├── solution.py
├── alert_feed.json
├── alert_digest.html
├── sample_data/
│   ├── day1.json
│   ├── day2.json
│   └── ...
```

---

## 🔌 Integration

This project integrates seamlessly with Sentio Mind via:

```
GET /get_alerts
```

* Returns: `alert_feed.json`
* No changes required in existing pipeline

---

## ⚠️ Constraints Followed

* ✅ No OpenCV / video processing
* ✅ JSON schema unchanged
* ✅ Offline HTML (no CDN)
* ✅ Python 3.9+ compatible
* ✅ Function signatures preserved

---

## 🚀 Future Improvements

* Add trend visualization (sparklines)
* Severity scoring model
* Real-time alert streaming
* ML-based anomaly detection

---
