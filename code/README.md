# sp-repo

to run in  ubuntu:

python3 -m venv .venv
source .venv/bin/activate



To run the tests, use:

python3 -m evaluation.test



old device_test:

import psutil
import tracemalloc
import torch

def record_device_metrics():
    tracemalloc.start()
    cpu_before = psutil.cpu_percent()
    # run inference here
    cpu_after = psutil.cpu_percent()
    current, peak = tracemalloc.get_traced_memory()
    gpu_usage = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
    print("CPU:", cpu_after)
    print("Memory peak:", peak)
    print("GPU usage:", gpu_usage)
    tracemalloc.stop()

# Example usage:
record_device_metrics()
