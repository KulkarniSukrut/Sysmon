import pandas as pd
from sklearn.model_selection import train_test_split

input_file = r"C:\CTI_Pipeline\logs\labeled_events.csv"
output_dir = r"C:\CTI_Pipeline\data"

df = pd.read_csv(input_file)

print(f"[+] Total samples: {len(df)}")

train_df, temp = train_test_split(df, 
                                  test_size=0.30, 
                                  random_state=42, 
                                  stratify=df["label"])

val_df, test_df = train_test_split(temp,
                                   test_size=0.50,
                                   random_state=42,
                                   stratify=temp["label"])

train_df.to_csv(f"{output_dir}/train.csv", index=False)
val_df.to_csv(f"{output_dir}/val.csv", index=False)
test_df.to_csv(f"{output_dir}/test.csv", index=False)

print("\nSplit Completed:")
print(f"Train: {len(train_df)}")
print(f"Validation: {len(val_df)}")
print(f"Test: {len(test_df)}")
