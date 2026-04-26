import torch
from torch.utils.data import DataLoader
from transformers import DistilBertForSequenceClassification, BertForSequenceClassification, DistilBertTokenizerFast, BertTokenizerFast
from sklearn.metrics import accuracy_score, classification_report
import pandas as pd
from preprocessing.dataset import PrivacyDataset
from explainability.explain_manager import explain

def evaluate_model(model_type: str, model_dir: str, test_csv: str, batch_size=16, max_length=128):
    """
    Evaluate any transformer model (DistilBERT or BERT) o                                                                                                                                                                                       n a test dataset.
    Returns accuracy, classification report (string), and predictions list.
    """
    device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
    print(f"Using device: {device}")

    # Load model and tokenizer
    if model_type.lower() == "distilbert":
        model = DistilBertForSequenceClassification.from_pretrained(model_dir)
        tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
    else:
        model = BertForSequenceClassification.from_pretrained(model_dir)
        tokenizer = BertTokenizerFast.from_pretrained('bert-base-uncased')

    model.to(device)
    model.eval()

    # Load dataset
    test_df = pd.read_csv(test_csv)
    test_encodings = tokenizer(
        test_df["text"].tolist(),
        truncation=True,
        padding=True,
        max_length=max_length
    )

    label_mapping = {'risk': 1, 'safe': 0}
    test_labels = [label_mapping[l] for l in test_df["Label"]]

    test_dataset = PrivacyDataset(test_encodings, test_labels)
    test_loader = DataLoader(test_dataset, batch_size=batch_size)

    # Evaluation loop
    predictions = []
    true_labels = []

    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)

            outputs = model(input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=1)

            predictions.extend(preds.cpu().numpy())
            true_labels.extend(labels.cpu().numpy())

    acc = round(accuracy_score(true_labels, predictions), 4)
    report_dict = classification_report(true_labels, predictions, target_names=['safe','risk'], output_dict=True)
    return acc, report_dict, predictions

def evaluate_distilbert_xai(model_dir, test_csv, batch_size=16, max_length=128, xai_method="shap"):
    device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
    print(f"Using device: {device}")
    model = DistilBertForSequenceClassification.from_pretrained(model_dir)
    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
    model.to(device)
    model.eval()
    test_df = pd.read_csv(test_csv)
    test_encodings = tokenizer(
        test_df["text"].tolist(),
        truncation=True,
        padding=True,
        max_length=max_length
    )
    label_mapping = {'risk': 1, 'safe': 0}
    test_labels = [label_mapping[l] for l in test_df["Label"]]
    test_dataset = PrivacyDataset(test_encodings, test_labels)
    test_loader = torch.utils.data.DataLoader(test_dataset, batch_size=batch_size)
    predictions = []
    true_labels = []
    explanations = []
    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)
            outputs = model(input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=1)
            predictions.extend(preds.cpu().numpy())
            true_labels.extend(labels.cpu().numpy())
    acc = round(accuracy_score(true_labels, predictions), 4)
    report = classification_report(true_labels, predictions, target_names=['safe','risk'], output_dict=False)
    # Generate XAI explanations for each post
    for text in test_df["text"].tolist():
        result = explain(text, method=xai_method)
        explanations.append(result)
    return acc, report, predictions, explanations
