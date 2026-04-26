import numpy as np
import time
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os

#measure latency of chosen model
def measure_latency(model, tokenizer, text, runs=20, device='cuda', 
                    model_name="Model"):
    latencies = []
    
    inputs = tokenizer(text, return_tensors='pt',
                      truncation=True, 
                      padding=True)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    # warmup runs - not counted in results
    print(f"Warming up {model_name}...")
    for _ in range(3):
        with torch.no_grad():
            _ = model(**inputs)
    
    # actual measured runs
    for _ in range(runs):
        start = time.perf_counter()  # more precise than time.time()
        with torch.no_grad():
            outputs = model(**inputs)
        end = time.perf_counter()
        latencies.append(end - start)
    
    mean = np.mean(latencies)
    std = np.std(latencies)
    median = np.median(latencies)
    
    print(f"{model_name} over {runs} runs:")
    print(f"  Mean:   {mean:.4f}s ± {std:.4f}s")
    print(f"  Median: {median:.4f}s")
    print(f"  Min:    {min(latencies):.4f}s")
    print(f"  Max:    {max(latencies):.4f}s")
    print()
    
    return mean, std

# measure full pipeline latency (tokenization + model inference)
def measure_full_pipeline(model, tokenizer, text, runs=20,
                          device='cuda', model_name="Model"):
    """Measures full pipeline including tokenization."""
    
    # Warmup
    print(f"Warming up {model_name} (full pipeline)...")
    for _ in range(3):
        inputs = tokenizer(text, return_tensors='pt',
                          truncation=True,
                          padding=True)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            _ = model(**inputs)
    
    latencies = []
    for _ in range(runs):
        start = time.perf_counter()
        
        # Tokenization included
        inputs = tokenizer(text, return_tensors='pt',
                          truncation=True,
                          padding=True)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model(**inputs)
        
        end = time.perf_counter()
        latencies.append(end - start)
    
    mean = np.mean(latencies)
    std = np.std(latencies)
    
    print(f"{model_name} - Full Pipeline over {runs} runs:")
    print(f"  Mean:   {mean:.4f}s ± {std:.4f}s")
    print(f"  Median: {np.median(latencies):.4f}s")
    print(f"  Min:    {min(latencies):.4f}s")
    print(f"  Max:    {max(latencies):.4f}s")
    print()
    
    return mean, std

# call with explicit names
sample_text = "please call me at 555-1234, I live at 123 Main Street"

# load models and tokenizers
device = 'cuda' if torch.cuda.is_available() else 'cpu'
base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

#sets up paths and loads models 
distilbert_model_path = os.path.join(base_path, 'models', 'distilbert', 'final_model')
bert_model_path = os.path.join(base_path, 'models', 'bert', 'final_model')

distilbert_tokenizer = AutoTokenizer.from_pretrained(distilbert_model_path)
distilbert_model = AutoModelForSequenceClassification.from_pretrained(distilbert_model_path).to(device)

bert_tokenizer = AutoTokenizer.from_pretrained(bert_model_path)
bert_model = AutoModelForSequenceClassification.from_pretrained(bert_model_path).to(device)



# measure latency for each model
distilbert_mean, distilbert_std = measure_latency(
    distilbert_model, distilbert_tokenizer, 
    sample_text, runs=20, device=device, model_name="DistilBERT")

bert_mean, bert_std = measure_latency(
    bert_model, bert_tokenizer, 
    sample_text, runs=20, device=device, model_name="BERT")

# measure full pipeline latency for each model
distilbert_mean, distilbert_std = measure_full_pipeline(
    distilbert_model, distilbert_tokenizer, 
    sample_text, runs=20, device=device, model_name="DistilBERT")

bert_mean, bert_std = measure_full_pipeline(
    bert_model, bert_tokenizer, 
    sample_text, runs=20, device=device, model_name="BERT")
