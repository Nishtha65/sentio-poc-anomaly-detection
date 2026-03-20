import os
import json
import numpy as np

# -----------------------------
# LOAD DATA
# -----------------------------
def load_data(folder="sample_data"):
    data = []
    files = sorted(os.listdir(folder))

    for file in files:
        if file.endswith(".json"):
            with open(os.path.join(folder, file)) as f:
                d = json.load(f)
                data.append(d)

    return data


# -----------------------------
# BASELINE
# -----------------------------
def compute_baseline(data):
    baseline_days = data[:3] if len(data) >= 3 else data

    baseline = {
        "wellbeing": np.mean([d["wellbeing_score"] for d in baseline_days]),
        "social": np.mean([d["social_engagement"] for d in baseline_days]),
        "energy": np.mean([d["energy"] for d in baseline_days]),
    }

    std_dev = np.std([d["wellbeing_score"] for d in baseline_days])

    return baseline, std_dev


# -----------------------------
# ANOMALY DETECTION
# -----------------------------
def detect_anomalies(data, baseline, std_dev):
    alerts = []

    # dynamic threshold
    drop_threshold = 20
    if std_dev > 15:
        drop_threshold *= 1.5

    # trackers
    low_streak = 0
    gaze_streak = 0
    absence_streak = 0
    improving_streak = 0

    prev_wellbeing = None

    for i, d in enumerate(data):
        date = d["date"]
        wellbeing = d["wellbeing_score"]
        social = d["social_engagement"]
        eye = d["eye_contact"]
        energy = d["energy"]
        present = d["person_detected"]

        # -------------------------
        # 1. SUDDEN DROP
        # -------------------------
        if wellbeing < baseline["wellbeing"] - drop_threshold:
            alerts.append({
                "type": "SUDDEN_DROP",
                "date": date,
                "severity": "HIGH",
                "message": "Wellbeing dropped sharply"
            })

        # -------------------------
        # 2. SUSTAINED LOW
        # -------------------------
        if wellbeing < 45:
            low_streak += 1
            if low_streak >= 3:
                alerts.append({
                    "type": "SUSTAINED_LOW",
                    "date": date,
                    "severity": "HIGH",
                    "message": "Wellbeing critically low for 3+ days"
                })
        else:
            low_streak = 0

        # -------------------------
        # 3. SOCIAL WITHDRAWAL
        # -------------------------
        if (baseline["social"] - social >= 25) and (eye < 0.3):
            alerts.append({
                "type": "SOCIAL_WITHDRAWAL",
                "date": date,
                "severity": "MEDIUM",
                "message": "Low social engagement + poor eye contact"
            })

        # -------------------------
        # 4. HYPERACTIVITY SPIKE
        # -------------------------
        if energy > baseline["energy"] + 40:
            alerts.append({
                "type": "HYPERACTIVITY_SPIKE",
                "date": date,
                "severity": "MEDIUM",
                "message": "Energy spike detected"
            })

        # -------------------------
        # 5. REGRESSION
        # -------------------------
        if prev_wellbeing is not None:
            if wellbeing > prev_wellbeing:
                improving_streak += 1
            else:
                if improving_streak >= 3 and (prev_wellbeing - wellbeing > 15):
                    alerts.append({
                        "type": "REGRESSION",
                        "date": date,
                        "severity": "HIGH",
                        "message": "Recovery reversed with sharp drop"
                    })
                improving_streak = 0

        prev_wellbeing = wellbeing

        # -------------------------
        # 6. GAZE AVOIDANCE
        # -------------------------
        if eye == 0:
            gaze_streak += 1
            if gaze_streak >= 3:
                alerts.append({
                    "type": "GAZE_AVOIDANCE",
                    "date": date,
                    "severity": "MEDIUM",
                    "message": "No eye contact for 3+ days"
                })
        else:
            gaze_streak = 0

        # -------------------------
        # 7. ABSENCE FLAG
        # -------------------------
        if not present:
            absence_streak += 1
            if absence_streak >= 2:
                alerts.append({
                    "type": "ABSENCE_FLAG",
                    "date": date,
                    "severity": "HIGH",
                    "message": "Student absent for 2+ days"
                })
        else:
            absence_streak = 0

    return alerts


# -----------------------------
# SAVE JSON
# -----------------------------
def save_json(alerts):
    with open("alert_feed.json", "w") as f:
        json.dump(alerts, f, indent=4)


# -----------------------------
# GENERATE HTML
# -----------------------------
def generate_html(alerts):
    rows = ""

    for a in alerts:
        color = "red" if a["severity"] == "HIGH" else "orange"

        rows += f"""
        <tr>
            <td>{a['date']}</td>
            <td>{a['type']}</td>
            <td style="color:{color}">{a['severity']}</td>
            <td>{a['message']}</td>
        </tr>
        """

    html = f"""
    <html>
    <head>
        <title>Alert Digest</title>
        <style>
            body {{ font-family: Arial; padding: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ccc; padding: 10px; }}
            th {{ background-color: #f4f4f4; }}
        </style>
    </head>

    <body>
        <h1>Student Alert Digest</h1>

        <table>
            <tr>
                <th>Date</th>
                <th>Alert Type</th>
                <th>Severity</th>
                <th>Message</th>
            </tr>

            {rows}

        </table>
    </body>
    </html>
    """

    with open("alert_digest.html", "w") as f:
        f.write(html)


# -----------------------------
# MAIN
# -----------------------------
def main():
    data = load_data()

    if len(data) == 0:
        print("No data found!")
        return

    baseline, std_dev = compute_baseline(data)

    alerts = detect_anomalies(data, baseline, std_dev)

    save_json(alerts)
    generate_html(alerts)

    print("✅ Done!")
    print("Generated: alert_feed.json & alert_digest.html")


if __name__ == "__main__":
    main()