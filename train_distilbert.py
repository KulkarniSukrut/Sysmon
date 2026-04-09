import pandas as pd
from datasets import Dataset, DatasetDict
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
)
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

DATA_DIR = r"C:\CTI_Pipeline\data"
MODEL_DIR = r"C:\CTI_Pipeline\models\distilbert"

train_df = pd.read_csv(f"{DATA_DIR}/train.csv")
val_df   = pd.read_csv(f"{DATA_DIR}/val.csv")
test_df  = pd.read_csv(f"{DATA_DIR}/test.csv")

# Encode labels
label_map = {"benign": 0, "malicious": 1}
train_df["label"] = train_df["label"].map(label_map)
val_df["label"] = val_df["label"].map(label_map)
test_df["label"] = test_df["label"].map(label_map)

# Remove NAs
for df in (train_df, val_df, test_df):
    df.dropna(subset=["command_line_cleaned"], inplace=True)

tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

def tokenize(batch):
    texts = batch["command_line_cleaned"]
    texts = [str(t) if t is not None else "" for t in texts]
    return tokenizer(texts, truncation=True, padding="max_length", max_length=128)

dataset = DatasetDict({
    "train": Dataset.from_pandas(train_df),
    "validation": Dataset.from_pandas(val_df),
    "test": Dataset.from_pandas(test_df),
})

dataset = dataset.map(tokenize, batched=True)
dataset = dataset.remove_columns(["command_line_cleaned"])

model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased", num_labels=2
)

def compute_metrics(p):
    preds = p.predictions.argmax(-1)
    precision, recall, f1, _ = precision_recall_fscore_support(
        p.label_ids, preds, average="binary", zero_division=0)
    acc = accuracy_score(p.label_ids, preds)
    return {"accuracy": acc, "precision": precision, "recall": recall, "f1": f1}

training_args = TrainingArguments(
    output_dir=MODEL_DIR,
    learning_rate=3e-5,
    per_device_train_batch_size=4,
    num_train_epochs=4,
    weight_decay=0.01,
    logging_steps=5,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
    eval_dataset=dataset["validation"],
    compute_metrics=compute_metrics,
)

trainer.train()

print("Evaluating Test Set...")
metrics = trainer.evaluate(dataset["test"])
print(metrics)

trainer.save_model(MODEL_DIR)
print(f"[+] Model saved here: {MODEL_DIR}")
