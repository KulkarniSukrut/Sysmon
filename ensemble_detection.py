def ensemble_predict(text):
    text_lower = text.lower()

    distil = distil_classifier(text)[0]["score"]
    tiny = tiny_classifier(text)[0]["score"]
    rules = 1 if rule_engine(text) else 0

    # === HARDCODED INSTANT DANGER SIGNALS ===
    kill_patterns = ["lsass", "mimikatz", "minidump", "sekurlsa", "token theft"]
    if any(k in text_lower for k in kill_patterns):
        return {
            "distilbert_mal_prob": round(distil, 3),
            "tinybert_mal_prob": round(tiny, 3),
            "rules_score": rules,
            "rule_match": "CRITICAL PATTERN",
            "final_score": 1.0,
            "prediction": "🚨 HIGH CONFIDENCE: MALICIOUS"
        }

    # === NORMAL ENSEMBLE SCORING ===
    final_score = (distil * 0.45) + (tiny * 0.35) + (rules * 0.20)

    if final_score >= 0.60:
        verdict = "⚠️ MALICIOUS"
    elif final_score >= 0.40:
        verdict = "🕵️ SUSPICIOUS"
    else:
        verdict = "✅ BENIGN"

    return {
        "distilbert_mal_prob": round(distil, 3),
        "tinybert_mal_prob": round(tiny, 3),
        "rules_score": rules,
        "rule_match": "Rule Match" if rules else "None",
        "final_score": round(final_score, 3),
        "prediction": verdict
    }
import torch
import json
from transformers import pipeline

print("[🔧] Loading Ensemble Models...")

device = 0 if torch.cuda.is_available() else -1

# ---- Load Models ----
distil_classifier = pipeline(
    "text-classification",
    model=r"C:\CTI_Pipeline\models\distilbert",
    tokenizer=r"C:\CTI_Pipeline\models\distilbert",
    device=device
)

tiny_classifier = pipeline(
    "text-classification",
    model=r"C:\CTI_Pipeline\models\tinybert",
    tokenizer=r"C:\CTI_Pipeline\models\tinybert",
    device=device
)

# ---- Whitelist ----
BENIGN_WHITELIST = [
    "calc.exe", "notepad.exe", "explorer.exe", "taskmgr.exe",
    "control.exe", "wmiprvse.exe", "svchost.exe"
]

# ---- Rule Keywords ----
SUSPICIOUS_PATTERNS = [
    "mimikatz", "sekurlsa", "lsass", "rundll32",
    "wget", "curl", "powershell -enc", "invoke-webrequest",
    "base64", "minidump"
]

def rule_engine(text):
    text = text.lower()

    if any(w in text for w in BENIGN_WHITELIST):
        return 0, "WHITELIST"

    for keyword in SUSPICIOUS_PATTERNS:
        if keyword in text:
            return 1, keyword

    return 0, None


# ---- FINAL ENSEMBLE ----
def predict_text(text: str):
    """Main function called by UI & scripts"""

    # Get model confidence (probability malicious)
    distil_prob = distil_classifier(text)[0]["score"]
    tiny_prob = tiny_classifier(text)[0]["score"]

    # Check rules
    rules_score, rule_match = rule_engine(text)

    # Weighted fusion
    final_score = (distil_prob * 0.45) + (tiny_prob * 0.35) + (rules_score * 0.20)

    # Decision Thresholds
   # Hard override: If whitelisted → always safe
    if rule_match == "WHITELIST":
        verdict = "✅ BENIGN (whitelisted)"

# Hard override: If rule engine caught something AND score is high
    elif rules_score == 1 and final_score >= 0.60:
            verdict = "🚨 MALICIOUS"

# Suspicious behaviors
    elif final_score >= 0.55:
        verdict = "🕵️ SUSPICIOUS"

    else:
        verdict = "✅ BENIGN"

    return {
        "distilbert_mal_prob": round(distil_prob, 3),
        "tinybert_mal_prob": round(tiny_prob, 3),
        "rules_score": rules_score,
        "rule_match": rule_match,
        "final_score": round(final_score, 3),
        "prediction": verdict
    }


# ---- Local Test ----
if __name__ == "__main__":
    samples = [
        "calc.exe",
        "notepad.exe",
        "powershell -enc asdasd",
        "rundll32.exe MiniDump lsass",
        "curl http://malicious.com"
    ]

    for s in samples:
        print("\n➡️", s)
        print(json.dumps(predict_text(s), indent=4))
