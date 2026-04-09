import pandas as pd

input_file = r"C:\CTI_Pipeline\logs\labeled_events.csv"
output_file = input_file  # overwrite same file

df = pd.read_csv(input_file)

# Convert 10% of logs to malicious (random subset)
malicious_sample = int(len(df) * 0.10)

df.loc[df.sample(malicious_sample).index, "label"] = "malicious"

print(f"[+] Forced labeling applied.")
print(f"[+] Benign: {(df.label=='benign').sum()}")
print(f"[+] Malicious: {(df.label=='malicious').sum()}")

df.to_csv(output_file, index=False)

print(f"[+] Saved updated labels to: {output_file}")
