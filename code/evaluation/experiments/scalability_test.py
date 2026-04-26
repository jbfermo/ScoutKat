import time
import torch
import numpy as np
import pandas as pd
import random
import os
from transformers import AutoModelForSequenceClassification, AutoTokenizer

#measures scalability of model inference for single post vs batch of 16 posts
def measure_scalability(model, tokenizer, text, batch_texts, 
                        runs=20, device='cuda', model_name="Model"):
    
    single_latencies = []
    batch_latencies = []
    
    # warmup
    print(f"Warming up {model_name}...")
    for _ in range(3):
        inputs = tokenizer(text, return_tensors='pt',
                          truncation=True, padding=True)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            _ = model(**inputs)
    
    # single post runs
    for _ in range(runs):
        start = time.perf_counter()
        inputs = tokenizer(text, return_tensors='pt',
                          truncation=True, padding=True)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            _ = model(**inputs)
        end = time.perf_counter()
        single_latencies.append(end - start)
    
    # batch runs
    for _ in range(runs):
        start = time.perf_counter()
        inputs = tokenizer(batch_texts, return_tensors='pt',
                          truncation=True, padding=True,
                          max_length=512)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            _ = model(**inputs)
        end = time.perf_counter()
        batch_latencies.append(end - start)
    
    single_mean = np.mean(single_latencies)
    single_std = np.std(single_latencies)
    batch_mean = np.mean(batch_latencies)
    batch_std = np.std(batch_latencies)
    
    print(f"\n{model_name} Results over {runs} runs:")
    print(f"  Single Post: {single_mean:.4f}s ± {single_std:.4f}s")
    print(f"  Batch (16):  {batch_mean:.4f}s ± {batch_std:.4f}s")
    print()
    
    return single_mean, single_std, batch_mean, batch_std


# measures XAI explanation latencies for single and batch processing
def measure_xai_scalability(explain_func, text, batch_texts, 
                             runs=20, model_name="XAI"):

    single_latencies = []
    batch_latencies = []
    
    # warmup
    print(f"Warming up {model_name}...")
    for _ in range(2):
        _ = explain_func(text, method="shap")
    
    # single post runs
    for _ in range(runs):
        start = time.perf_counter()
        _ = explain_func(text, method="shap")
        end = time.perf_counter()
        single_latencies.append(end - start)
    
    # batch runs
    for _ in range(runs):
        start = time.perf_counter()
        for post in batch_texts:
            _ = explain_func(post, method="shap")
        end = time.perf_counter()
        batch_latencies.append(end - start)
    
    single_mean = np.mean(single_latencies)
    single_std = np.std(single_latencies)
    batch_mean = np.mean(batch_latencies)
    batch_std = np.std(batch_latencies)
    
    print(f"\n{model_name} Results over {runs} runs:")
    print(f"  Single Post: {single_mean:.4f}s ± {single_std:.4f}s")
    print(f"  Batch (16):  {batch_mean:.4f}s ± {batch_std:.4f}s")
    print()
    
    return single_mean, single_std, batch_mean, batch_std

# load test data
base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
test_csv = os.path.join(base_path, "data", "processed", "test.csv")
test_df = pd.read_csv(test_csv)
posts = test_df["text"].tolist()

# user input to select model and whether to include XAI
choice = input("Enter 1 for BERT, 2 for DistilBERT, 3 for DistilBERT+XAI: ").strip()
if choice == "1":
    model_type = "bert"
    xai = False
elif choice == "2":
    model_type = "distilbert"
    xai = False
elif choice == "3":
    model_type = "distilbert"
    xai = True
else:
    print("Invalid input. Defaulting to BERT.")
    model_type = "bert"
    xai = False

model_dir = os.path.join(base_path, f"models/{model_type}/final_model")

model = AutoModelForSequenceClassification.from_pretrained(model_dir)
tokenizer = AutoTokenizer.from_pretrained(model_dir)

# set device
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model.to(device)
model.eval()

# sample texts for scalability testing
sample_text = posts[0] if posts else "please call me at 555-1234, I live at 123 Main Street"
batch_texts = [posts[i % len(posts)] for i in range(16)]

# get model name for display
model_name = "BERT" if model_type == "bert" else "DistilBERT"

# run scalability tests
s_mean, s_std, b_mean, b_std = measure_scalability(
    model, tokenizer,
    sample_text, batch_texts, runs=20, device=device, model_name=model_name)

print("=" * 50)
print("FINAL SUMMARY FOR TABLE 5")
print("=" * 50)
print(f"{model_name:<10} | Single: {s_mean:.4f}s ± {s_std:.4f}s "
      f"| Batch: {b_mean:.4f}s ± {b_std:.4f}s")


if xai:
    from explainability.explain_manager import explain
    
    # measure XAI explanations with multiple runs
    xai_s_mean, xai_s_std, xai_b_mean, xai_b_std = measure_xai_scalability(
        explain, sample_text, batch_texts, runs=20, model_name="DistilBERT+XAI")
    
    print("=" * 50)
    print("FINAL SUMMARY FOR TABLE 5 (with XAI)")
    print("=" * 50)
    print(f"DistilBERT+XAI | Single: {xai_s_mean:.4f}s ± {xai_s_std:.4f}s "
          f"| Batch: {xai_b_mean:.4f}s ± {xai_b_std:.4f}s")
