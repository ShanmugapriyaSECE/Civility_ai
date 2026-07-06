import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments
)

# =========================
# 1. LOAD DATA
# =========================
df = pd.read_csv(r"C:\Users\Acer\Documents\projects\Civility.ai\team40\backend\train_derived_clean.csv")

# Drop any NaN just in case
df = df.dropna()
df = df.sample(20000, random_state=42)


# Inputs and labels
X = df["comment_text"]
y = df[["cyberbullying", "harassment", "threat_label", "profanity"]]

# =========================
# 2. TRAIN / VAL SPLIT
# =========================
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.1, random_state=42
)

# =========================
# 3. TOKENIZER
# =========================
tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")

def tokenize(texts):
    return tokenizer(
        texts.tolist(),
        padding=True,
        truncation=True,
        max_length=64,
        return_tensors="pt"
    )

train_encodings = tokenize(X_train)
val_encodings = tokenize(X_val)

# =========================
# 4. DATASET CLASS
# =========================
class CivilityDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels.values

    def __getitem__(self, idx):
        item = {key: val[idx] for key, val in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx], dtype=torch.float)
        return item

    def __len__(self):
        return len(self.labels)

train_dataset = CivilityDataset(train_encodings, y_train)
val_dataset = CivilityDataset(val_encodings, y_val)

# =========================
# 5. MODEL
# =========================
model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=4,
    problem_type="multi_label_classification"
)

# =========================
# 6. TRAINING CONFIG
# =========================
training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=1,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    logging_dir="./logs",
    save_strategy="no"
)

# =========================
# 7. TRAINER
# =========================
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset
)

# =========================
# 8. TRAIN
# =========================
trainer.train()

# =========================
# 9. SAVE MODEL
# =========================
model.save_pretrained("civility_model")
tokenizer.save_pretrained("civility_model")

print("✅ Model training complete and saved!")