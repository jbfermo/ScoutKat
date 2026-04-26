import os
import sys
import torch
from torch.utils.data import DataLoader
from torch.optim import AdamW
from transformers import DistilBertForSequenceClassification, DistilBertTokenizerFast
from tqdm import tqdm
from sklearn.metrics import accuracy_score, classification_report

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, project_root)  # prepend to sys.path so imports work

from preprocessing.dataset import PrivacyDataset  # your existing dataset.py

# -----------------------------
# Config
# -----------------------------
model_name = "distilbert-base-uncased"
max_length = 128
batch_size = 16
epochs = 5
learning_rate = 2e-5

checkpoint_dir = os.path.join(project_root, "models", "distilbert", "checkpoints")
final_model_dir = os.path.join(project_root, "models", "distilbert", "final_model")

os.makedirs(checkpoint_dir, exist_ok=True)
os.makedirs(final_model_dir, exist_ok=True)

device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
print("Using device:", device)

# -----------------------------
# Load CSV splits
# -----------------------------
import pandas as pd

data_dir = os.path.join(project_root, "data", "processed")

train_df = pd.read_csv(os.path.join(data_dir, "train.csv"))
val_df   = pd.read_csv(os.path.join(data_dir, "val.csv"))
test_df  = pd.read_csv(os.path.join(data_dir, "test.csv"))

print(f"Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}")

# -----------------------------
# Tokenizer & Tokenize
# -----------------------------
tokenizer = DistilBertTokenizerFast.from_pretrained(model_name)

def tokenize_texts(df):
    return tokenizer(
        df["text"].tolist(),
        truncation=True,
        padding=True,
        max_length=max_length
    )

train_encodings = tokenize_texts(train_df)
val_encodings   = tokenize_texts(val_df)
test_encodings  = tokenize_texts(test_df)

# Map labels
label_mapping = {'risk': 1, 'safe': 0}
train_labels = [label_mapping[l] for l in train_df["Label"]]
val_labels   = [label_mapping[l] for l in val_df["Label"]]
test_labels  = [label_mapping[l] for l in test_df["Label"]]

# -----------------------------
# Create PrivacyDataset
# -----------------------------
train_dataset = PrivacyDataset(train_encodings, train_labels)
val_dataset   = PrivacyDataset(val_encodings, val_labels)
test_dataset  = PrivacyDataset(test_encodings, test_labels)

# -----------------------------
# DataLoaders
# -----------------------------
train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
val_loader   = DataLoader(val_dataset, batch_size=batch_size)
test_loader  = DataLoader(test_dataset, batch_size=batch_size)

# -----------------------------
# Model & Optimizer
# -----------------------------
model = DistilBertForSequenceClassification.from_pretrained(model_name, num_labels=2, dropout=0.3)
model.to(device)

optimizer = AdamW(model.parameters(), lr=learning_rate)

# -----------------------------
# Checkpoint
# -----------------------------
checkpoint_path = os.path.join(checkpoint_dir, "model_checkpoint.pt")
start_epoch = 0
if os.path.exists(checkpoint_path):
    print("Loading checkpoint...")
    checkpoint = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(checkpoint['model_state_dict'])
    optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
    start_epoch = checkpoint['epoch'] + 1
    print(f"Resuming from epoch {start_epoch}")
else:
    print("No checkpoint found. Starting fresh training.")

# -----------------------------
# Training Loop
# -----------------------------
for epoch in range(start_epoch, epochs):
    print(f"\nStarting Epoch {epoch}")
    model.train()
    loop = tqdm(train_loader, leave=True)

    for batch in loop:
        optimizer.zero_grad()
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['labels'].to(device)

        outputs = model(input_ids, attention_mask=attention_mask, labels=labels)
        loss = outputs.loss
        loss.backward()
        optimizer.step()

        loop.set_description(f"Epoch {epoch}")
        loop.set_postfix(loss=loss.item())

    # Save checkpoint
    torch.save({
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict()
    }, checkpoint_path)
    print(f"Checkpoint saved at end of epoch {epoch}")

print("\nTraining complete!")

# -----------------------------
# Save Final Model
# -----------------------------
model.save_pretrained(final_model_dir)
print(f"Final model saved to {final_model_dir}")
