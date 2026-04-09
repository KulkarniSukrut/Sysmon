import pandas as pd
import chromadb
from chromadb.config import Settings
import json
import re


PROCESS_ONLY_INDICATORS = {
    "mimikatz.exe": ("T1003", "Credential Dumping"),
    "nanodump.exe": ("T1003", "Credential Dumping"),
    "powershell.exe": ("T1059.001", "PowerShell Execution"),
    "rundll32.exe": ("T1218.011", "LOLBin Execution"),
    "wmic.exe": ("T1047", "WMI Execution"),
    "certutil.exe": ("T1105", "Payload Download/Manipulation"),
    "reg.exe": ("T1112", "Registry Modification"),
    "cmd.exe": ("T1059.003", "Command Execution"),
}

PATTERNS = {
    "T1059.001": [
        r"powershell",
        r"invoke-webrequest",
        r"-enc",
        r"base64",
        r"executionpolicy bypass",
    ],
    "T1558.003": [
        r"comsvcs\.dll",
        r"lsass",
        r"mimikatz",
        r"minidump",
        r"sekurlsa",
    ],
    "T1105": [
        r"http://",
        r"https://",
        r"wget",
        r"curl",
        r"certutil -urlcache",
    ],
    "T1547.001": [
        r"\\run",
        r"reg add",
        r"hkey_current_user",
    ]
}

def detect_attack_technique(command, image):
    text = f"{command} {image}".lower()

    # 1️⃣ Detect based on executable name alone
    img = image.lower() if isinstance(image, str) else ""
    if img in PROCESS_ONLY_INDICATORS:
        return PROCESS_ONLY_INDICATORS[img]

    # 2️⃣ Detect pattern inside command text
    for tech, rules in PATTERNS.items():
        for pattern in rules:
            if re.search(pattern, text):
                return tech, "Matched Behavior"

    return None, None

def label_dataset(benign_csv, malicious_csv, output_csv):
    """Label benign and malicious events"""
    print("Loading datasets...")
    
    # Load and parse both datasets
    benign_df = pd.read_csv(benign_csv)
    malicious_df = pd.read_csv(malicious_csv)
    
    # Parse if needed (assuming already parsed)
    # For this example, we'll use the preprocessed data
    
    # Load preprocessed events
    all_events = pd.read_csv(r"C:\CTI_Pipeline\logs\preprocessed_events.csv")
    
    # Label all as benign initially
    all_events['label'] = 'benign'
    all_events['mitre_technique'] = ''
    all_events['mitre_tactic'] = ''
    
    # Detect and label malicious patterns
    print("Detecting malicious patterns...")
    for idx, row in all_events.iterrows():
        technique_id, technique_name = detect_attack_technique(
            row['command_line_cleaned'],
            row['image_name']
        )
        
        if technique_id:
            all_events.at[idx, 'label'] = 'malicious'
            all_events.at[idx, 'mitre_technique'] = technique_id
            all_events.at[idx, 'mitre_tactic'] = technique_name
    
    # Statistics
    label_counts = all_events['label'].value_counts()
    print(f"\nLabeling Summary:")
    print(f"  Benign: {label_counts.get('benign', 0)}")
    print(f"  Malicious: {label_counts.get('malicious', 0)}")
    
    if 'malicious' in label_counts:
        print(f"\nMITRE ATT&CK Techniques Detected:")
        technique_counts = all_events[all_events['label'] == 'malicious']['mitre_technique'].value_counts()
        for tech, count in technique_counts.items():
            print(f"  {tech}: {count} events")
    
    # Save labeled dataset
    all_events.to_csv(output_csv, index=False)
    print(f"\n Saved labeled dataset to: {output_csv}")
    
    return all_events

def update_vectordb_labels(labeled_df):
    """Update ChromaDB with labels"""
    print("\nUpdating vector database with labels...")
    
    client = chromadb.PersistentClient(
        path=r"C:\CTI_Pipeline\vectordb",
        settings=Settings(anonymized_telemetry=False)
    )
    
    collection = client.get_collection("sysmon_events")
    
    # Update in batches
    batch_size = 1000
    for i in range(0, len(labeled_df), batch_size):
        batch = labeled_df.iloc[i:i+batch_size]
        
        ids = [f"event_{i+j}" for j in range(len(batch))]
        
        # Update metadata
        for j, (idx, row) in enumerate(batch.iterrows()):
            try:
                collection.update(
                    ids=[ids[j]],
                    metadatas=[{
                        'id': str(row['id']),
                        'timestamp': str(row['timestamp']),
                        'image_name': str(row['image_name']) if pd.notna(row['image_name']) else '',
                        'label': row['label'],
                        'mitre_technique': row['mitre_technique'] if pd.notna(row['mitre_technique']) else '',
                        'mitre_tactic': row['mitre_tactic'] if pd.notna(row['mitre_tactic']) else ''
                    }]
                )
            except Exception as e:
                pass  # Skip if event doesn't exist
    
    print("Updated vector database with labels")

if __name__ == "__main__":
    # Label events
    labeled_df = label_dataset(
        benign_csv=r"C:\CTI_Pipeline\logs\benign_events.csv",
        malicious_csv=r"C:\CTI_Pipeline\logs\malicious_events.csv",
        output_csv=r"C:\CTI_Pipeline\logs\labeled_events.csv"
    )
    
    # Update vector database
    update_vectordb_labels(labeled_df)
