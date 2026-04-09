import time
import json
import subprocess
from ensemble_detection import ensemble_predict

POLL_INTERVAL = 2  # seconds
LAST_EVENT_ID = None

print("[🔧] Loading Sysmon AI Monitor...")


def fetch_latest_sysmon_event():
    """Fetch latest Sysmon event from Windows event logs via PowerShell."""
    command = [
        "powershell.exe",
        "-Command",
        "Get-WinEvent -LogName 'Microsoft-Windows-Sysmon/Operational' | Select -First 1 | ConvertTo-Json -Depth 10"
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if not result.stdout.strip():
        return None

    try:
        return json.loads(result.stdout)
    except:
        return None


def extract_clean_command(event):
    """Extract clean text (CommandLine or Image path) for AI model."""
    
    msg = event.get("Message", "").lower()

    # Try extracting command line field from message text
    if "commandline:" in msg:
        cmd = msg.split("commandline:")[1].strip()
        cmd = cmd.split("parentcommandline:")[0]  # remove excess
        return cmd.strip()

    # Try extracting Image field
    if "image:" in msg:
        img = msg.split("image:")[1].strip()
        img = img.split("fileversion:")[0]
        return img.strip()

    # Fallback to truncated message
    return msg[:120]


print("\n[✔] Sysmon Real-Time Monitoring Started (Polling Mode)...\n")

try:
    while True:
        event = fetch_latest_sysmon_event()

        if event is None:
            time.sleep(POLL_INTERVAL)
            continue

        current_id = event.get("Id")

        # Prevent duplicates
        if current_id == LAST_EVENT_ID:
            time.sleep(POLL_INTERVAL)
            continue

        LAST_EVENT_ID = current_id

        # Raw event message
        message = event.get("Message", "").replace("\r", " ").replace("\n", " ")

        # Extract clean data for AI
        clean_input = extract_clean_command(event)

        print("\n---------------------------")
        print(f"📌 NEW EVENT — Sysmon ID: {current_id}")
        print(f"📄 Clean Extracted Command: {clean_input}")

        # Run through your AI detection
        result = ensemble_predict(clean_input)

        print("\n🔍 AI Verdict:")
        print(json.dumps(result, indent=4))

        time.sleep(POLL_INTERVAL)

except KeyboardInterrupt:
    print("\n🛑 Monitoring stopped by user.")
