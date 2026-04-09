from transformers import AutoTokenizer

# Load tokenizer from the base model you trained from
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

# Save tokenizer to your trained model folder
save_path = r"C:\CTI_Pipeline\models\distilbert"
tokenizer.save_pretrained(save_path)

print(f"Tokenizer saved to: {save_path}")
