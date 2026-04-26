import psutil
import tracemalloc
import torch
import time
import pandas as pd
from evaluation.evaluate import evaluate_model

def record_device_metrics(model_type="distilbert", model_dir="models/distilbert/final_model", test_csv="data/processed/test.csv", batch_size=16):
    tracemalloc.start()
    cpu_before = psutil.cpu_percent(interval=1)
    mem_before = psutil.virtual_memory().used
    start = time.time()
    acc, report, preds = evaluate_model(model_type, model_dir, test_csv, batch_size=batch_size)
    end = time.time()
    cpu_after = psutil.cpu_percent(interval=1)
    mem_after = psutil.virtual_memory().used
    current, peak = tracemalloc.get_traced_memory()
    gpu_usage = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
    latency = end - start
    print(f"Latency: {latency:.2f} s")
    print(f"CPU Usage: {cpu_after}%")
    print(f"Memory Usage: {(mem_after - mem_before)/1e6:.2f} MB (delta)")
    print(f"GPU Usage: {gpu_usage/1e6:.2f} MB")
    print(f"Accuracy: {acc}")
    tracemalloc.stop()

if __name__ == "__main__":
    record_device_metrics()
