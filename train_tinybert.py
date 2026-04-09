import pandas as pd
from datasets import Dataset, DatasetDict
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

# Load split data
train_df = pd.read_csv(r"C:\CTI_Pipeline\data\train.csv")
val_df = pd.read_csv(r"C:\CTI_Pipeline\data\val.csv")
test_df = pd.read_csv(r"C:\CTI_Pipeline\data\test.csv")

# ---- FIX LABEL FORMAT ----
label_map = {"benign": 0, "malicious": 1}
for df in [train_df, val_df, test_df]:
    df["label"] = df["label"].map(label_map).astype(int)
    df["command_line_cleaned"] = df["command_line_cleaned"].fillna("")

# Tokenizer
tokenizer = AutoTokenizer.from_pretrained("google/bert_uncased_L-2_H-128_A-2")

def tokenize(batch):
    return tokenizer(batch["command_line_cleaned"], truncation=True, padding=True, max_length=128)

dataset = DatasetDict({
    "train": Dataset.from_pandas(train_df),
    "validation": Dataset.from_pandas(val_df),
    "test": Dataset.from_pandas(test_df),
})

dataset = dataset.map(tokenize, batched=True)

# Remove unnecessary columns
cols_to_remove = [c for c in ["command_line_cleaned", "__index_level_0__", "token_type_ids"] if c in dataset["train"].column_names]
dataset = dataset.remove_columns(cols_to_remove)

# Model
model = AutoModelForSequenceClassification.from_pretrained("google/bert_uncased_L-2_H-128_A-2", num_labels=2)

training_args = TrainingArguments(
    output_dir=r"C:\CTI_Pipeline\models\tinybert",
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    num_train_epochs=4,
    logging_steps=50,

    eval_strategy="steps", 
    save_strategy="steps",        # MATCHES eval

    save_steps=200,
    eval_steps=200,
    load_best_model_at_end=True,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
    eval_dataset=dataset["validation"],
)

trainer.train()

print("\n[✔] Evaluating TinyBERT on Test Data...\n")
results = trainer.evaluate(dataset["test"])
print(results)

model.save_pretrained(r"C:\CTI_Pipeline\models\tinybert")
tokenizer.save_pretrained(r"C:\CTI_Pipeline\models\tinybert")

print("\n🚀 [+] TinyBERT Saved Successfully!")
