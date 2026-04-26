from matplotlib import pyplot as plt
import torch
import pandas as pd
from transformers import DistilBertForSequenceClassification, DistilBertTokenizerFast
from sklearn.metrics import accuracy_score, classification_report
from preprocessing.dataset import PrivacyDataset
from explainability.explain_manager import explain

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

def plot_precision(models, precision):
    plt.bar(models, precision)
    plt.title("Precision Comparison")
    plt.show()

def plot_latency_vs_model_size(model_sizes, latency):
    plt.plot(model_sizes, latency)
    plt.xlabel("Model size")
    plt.ylabel("Latency")
    plt.show()

def plot_cpu_gpu(time_steps, cpu_usage, gpu_usage):
    plt.stackplot(time_steps, cpu_usage, gpu_usage)
    plt.show()

# usage:
model_dir = "models/distilbert/final_model"
test_csv = "data/processed/test.csv"
acc, report, preds, xai_expls = evaluate_distilbert_xai(model_dir, test_csv)
print(acc)
print(report)
print(xai_expls[0])
