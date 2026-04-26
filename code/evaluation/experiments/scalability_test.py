import time
import torch
from torch.utils.data import DataLoader

def single_post_test(model, tokenizer, posts):
    latencies = []
    for post in posts:
        start = time.time()
        inputs = tokenizer(post, return_tensors="pt", truncation=True, padding=True)
        outputs = model(**inputs)
        end = time.time()
        latencies.append(end - start)
    avg_latency = sum(latencies) / len(latencies)
    return avg_latency

def batch_test(model, tokenizer, posts, batch_size=32):
    loader = DataLoader(posts, batch_size=batch_size)
    start = time.time()
    for batch in loader:
        inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True)
        outputs = model(**inputs)
    end = time.time()
    return end - start

# Example usage:
# avg_latency = single_post_test(model, tokenizer, posts)
# batch_latency = batch_test(model, tokenizer, posts)


#model_dir = f"models/{model_type}/final_model"


# Example usage


import pandas as pd
test_csv = "data/processed/test.csv"
test_df = pd.read_csv(test_csv)
posts = test_df["text"].tolist()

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

model_dir = f"models/{model_type}/final_model"

from transformers import AutoModelForSequenceClassification, AutoTokenizer
model = AutoModelForSequenceClassification.from_pretrained(model_dir)
tokenizer = AutoTokenizer.from_pretrained(model_dir)

import random
# Single post latency: random one post
single_post = random.choice(posts)
single_latency = single_post_test(model, tokenizer, [single_post])
print("Single post latency:", single_latency)

# Batch latency: random batch of 32 posts
batch_posts = random.sample(posts, min(16, len(posts)))
batch_latency = batch_test(model, tokenizer, batch_posts, batch_size=16)
print("Batch latency (16 posts):", batch_latency)

if xai:
    from explainability.explain_manager import explain
    # Single post XAI latency
    xai_start = time.time()
    xai_result = explain(single_post, method="shap")  # or method="shap"
    #torch.cuda.empty_cache()
    xai_single_latency = time.time() - xai_start
    print("Single post XAI latency:", xai_single_latency)
    # Batch XAI latency
    xai_batch_start = time.time()
    for post in batch_posts:
        explain(post, method="shap")  # or method="shap"
        #torch.cuda.empty_cache()
    xai_batch_latency = time.time() - xai_batch_start
    print(f"Batch XAI latency ({len(batch_posts)} posts):", xai_batch_latency)
