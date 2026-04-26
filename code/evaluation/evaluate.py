import torch
from torch.utils.data import DataLoader
from transformers import DistilBertForSequenceClassification, BertForSequenceClassification, DistilBertTokenizerFast, BertTokenizerFast
from sklearn.metrics import accuracy_score, classification_report
import pandas as pd
from preprocessing.dataset import PrivacyDataset
from explainability.explain_manager import explain
import shap
import numpy as np
import os

#evaluate bert or distillbert , returns accuracy, classification report, predictions list, and explanations list
def evaluate_model(model_type: str, model_dir: str, test_csv: str, batch_size=16, max_length=128):
    device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
    print(f"Using device: {device}")

    # load model and tokenizer
    if model_type.lower() == "distilbert":
        model = DistilBertForSequenceClassification.from_pretrained(model_dir)
        tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")
    else:
        model = BertForSequenceClassification.from_pretrained(model_dir)
        tokenizer = BertTokenizerFast.from_pretrained('bert-base-uncased')

    model.to(device)
    model.eval()

    # load dataset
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

    # evaluation loop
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

# evaluate with XAI explanations, returns accuracy, classification report, predictions list, and explanations list
def evaluate_distilbert_xai(model_dir, test_csv, batch_size=16, max_length=128, xai_method="shap", output_dir="evaluation/xai_results"):
    device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
    print(f"Using device: {device}")
    
    # create output directory for visualizations
    os.makedirs(output_dir, exist_ok=True)
    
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
    all_shap_values = [] if xai_method == "shap" else None
    all_tokens = [] if xai_method == "shap" else None
    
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
    
    # generate XAI explanations for each post - batch process for efficiency
    print(f"Generating {xai_method.upper()} explanations for {len(test_df)} test samples...")
    for idx, text in enumerate(test_df["text"].tolist()):
        if (idx + 1) % 100 == 0:
            print(f"  Processed {idx + 1}/{len(test_df)} samples")
        result = explain(text, method=xai_method)
        explanations.append(result)
    
    # generate global SHAP visualizations (if using SHAP method)
    if xai_method == "shap":
        print("Generating global SHAP summary plots...")
        try:
            _generate_shap_global_plots(
                test_df["text"].tolist(), 
                explanations, 
                output_dir
            )
        except Exception as e:
            print(f"Warning: Could not generate SHAP plots: {e}")
    
    return acc, report, predictions, explanations

# helper function to generate global SHAP visualizations
def _generate_shap_global_plots(texts, explanations, output_dir):
    import matplotlib.pyplot as plt
    
    # extract token importance across all samples
    all_token_importances = {}
    
    for explanation in explanations:
        for token, score in explanation.get("key_tokens", []):
            token_str = str(token).strip()
            if token_str:
                if token_str not in all_token_importances:
                    all_token_importances[token_str] = []
                all_token_importances[token_str].append(abs(float(score)))
    
    # calculate mean importance per token
    token_mean_importance = {
        token: np.mean(scores) 
        for token, scores in all_token_importances.items()
    }
    
    # sort by importance
    sorted_tokens = sorted(
        token_mean_importance.items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:20]  # Top 20 tokens
    
    if sorted_tokens:
        tokens, importances = zip(*sorted_tokens)
        
        # create bar plot
        plt.figure(figsize=(12, 6))
        plt.barh(tokens, importances, color='steelblue')
        plt.xlabel('Mean Absolute SHAP Value')
        plt.ylabel('Token')
        plt.title('Global SHAP Feature Importance (Top 20 Tokens)')
        plt.tight_layout()
        plot_path = os.path.join(output_dir, 'shap_summary_bar_plot.png')
        plt.savefig(plot_path, dpi=100, bbox_inches='tight')
        plt.close()
        print(f"Saved SHAP summary bar plot to {plot_path}")
        
        # Create text file with full token rankings
        rankings_path = os.path.join(output_dir, 'shap_token_rankings.txt')
        with open(rankings_path, 'w') as f:
            f.write("Token Importance Rankings (Global)\n")
            f.write("=" * 50 + "\n\n")
            for i, (token, importance) in enumerate(sorted(token_mean_importance.items(), 
                                                            key=lambda x: x[1], reverse=True), 1):
                f.write(f"{i:3d}. {token:20s} : {importance:.6f}\n")
        print(f"Saved token rankings to {rankings_path}")
