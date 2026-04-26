from statsmodels.stats.contingency_tables import mcnemar
import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os
import sys

def run_mcnemar_test(y_true, y_pred_distilbert, y_pred_bert):
    # build contingency table
    # a = both correct, b = distilbert correct bert wrong
    # c = distilbert wrong bert correct, d = both wrong
    
    a = np.sum((y_pred_distilbert == y_true) & 
               (y_pred_bert == y_true))
    b = np.sum((y_pred_distilbert == y_true) & 
               (y_pred_bert != y_true))
    c = np.sum((y_pred_distilbert != y_true) & 
               (y_pred_bert == y_true))
    d = np.sum((y_pred_distilbert != y_true) & 
               (y_pred_bert != y_true))
    
    table = [[a, b], [c, d]]
    print(f"Contingency table: {table}")
    
    result = mcnemar(table, exact=True)
    print(f"McNemar statistic: {result.statistic:.4f}")
    print(f"p-value: {result.pvalue:.4f}")
    
    if result.pvalue < 0.05:
        print("Result: Statistically significant (p < 0.05)")
    else:
        print("Result: Not statistically significant (p >= 0.05)")
    
    return result

# loads test data
base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
test_data_path = os.path.join(base_path, 'data', 'processed', 'test.csv')
df_test = pd.read_csv(test_data_path)

# extract true labels and text
y_true = df_test['Label'].values
test_texts = df_test['text'].values

# convert labels to numeric (risk=1, safe=0)
y_true = np.array([1 if label.lower() == 'risk' else 0 for label in y_true])

# load models
device = 'cuda' if torch.cuda.is_available() else 'cpu'

distilbert_model_path = os.path.join(base_path, 'models', 'distilbert', 'final_model')
bert_model_path = os.path.join(base_path, 'models', 'bert', 'final_model')

distilbert_tokenizer = AutoTokenizer.from_pretrained(distilbert_model_path)
distilbert_model = AutoModelForSequenceClassification.from_pretrained(distilbert_model_path).to(device)
distilbert_model.eval()

bert_tokenizer = AutoTokenizer.from_pretrained(bert_model_path)
bert_model = AutoModelForSequenceClassification.from_pretrained(bert_model_path).to(device)
bert_model.eval()

# get predictions
y_pred_distilbert = []
y_pred_bert = []

print("Running predictions...")
with torch.no_grad():
    for text in test_texts:
        # DistilBERT predictions
        inputs_distilbert = distilbert_tokenizer(text, return_tensors='pt', truncation=True, padding=True).to(device)
        outputs_distilbert = distilbert_model(**inputs_distilbert)
        pred_distilbert = torch.argmax(outputs_distilbert.logits, dim=1).cpu().item()
        y_pred_distilbert.append(pred_distilbert)
        
        # BERT predictions
        inputs_bert = bert_tokenizer(text, return_tensors='pt', truncation=True, padding=True).to(device)
        outputs_bert = bert_model(**inputs_bert)
        pred_bert = torch.argmax(outputs_bert.logits, dim=1).cpu().item()
        y_pred_bert.append(pred_bert)

y_pred_distilbert = np.array(y_pred_distilbert)
y_pred_bert = np.array(y_pred_bert)

#actual run
print("Running McNemar test...")
run_mcnemar_test(y_true, y_pred_distilbert, y_pred_bert)