import pandas as pd
import time
import json
import warnings
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

warnings.filterwarnings("ignore")

LOG_PATH = r"C:\CTI_Pipeline\data\sysmon_events.csv"
ALERT_LOG = r"C:\CTI_Pipeline\alerts.json"

# ---------------- Load Models ----------------
print("[🔧] Loading Models...")

tiny_tokenizer = AutoTokenizer.from_pretrained(r"C:\CTI_Pipeline\models\tinybert")
tiny_model = AutoModelForSequenceClassification.from_pretrained(r"C:\CTI_Pipeline\models\tinybert")
tiny_classifier = pipeline("text-classification", model=tiny_model, tokenizer=tiny_tokenizer)

distil_tokenizer = AutoTokenizer.from_pretrained(r"C:\CTI_Pipeline\models\distilbert")
distil_model = AutoModelForSequenceClassification.from_pretrained(r"C:\CTI_Pipeline\models\distilbert")
distil_classifier = pipeline("text-classification", model=distil_model, tokenizer=distil_tokenizer)

print("[✔] Models Loaded. Starting Live Monitoring...\n")


def classify_event(text):
    """Runs text through both models and returns verdict."""
    tiny_pred = tiny_classifier(text)[0]['label']
    distil_pred = distil_classifier(text)[0]['label']

    if tiny_pred == "LABEL_1" and distil_pred == "LABEL_1":
        return "malicious"
    elif tiny_pred == "LABEL_1" or distil_pred == "LABEL_1":
        return "suspicious"
    return "benign"


def log_alert(event, label):
    alert = {
        "timestamp": str(event.get("timestamp")),
        "image": event.get("image_name"),
        "command": event.get("command_line_cleaned"),
        "prediction": label
    }

    with open(ALERT_LOG, "a") as f:
        f.write(json.dumps(alert) + "\n")

    print(f"\n🚨 **ALERT DETECTED:** {label.upper()} 🚨")
    print(json.dumps(alert, indent=4))


# ---------------- Monitoring Loop ----------------
last_seen = 0

while True:
    try:
        df = pd.read_csv(LOG_PATH)
        new_events = df.iloc[last_seen:]
        last_seen = len(df)

        for _, row in new_events.iterrows():
            text = str(row.get("command_line_cleaned", ""))

            if len(text.strip()) < 3:
                continue

            verdict = classify_event(text)

            if verdict != "benign":
                log_alert(row, verdict)

        time.sleep(10)

    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped by user.")
        break
    except Exception as e:
        print(f"[ERROR] {e}")
        time.sleep(5)
