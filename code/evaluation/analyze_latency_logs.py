import json
import numpy as np
import os
from pathlib import Path
from datetime import datetime

#analyze latency logs and generate statistics report (for table 8)
def analyze_latency_logs(log_file="latency_log.json", output_file=None):

    if not os.path.exists(log_file):
        print(f"Log file {log_file} not found.")
        print(f"   Place your latency_log.json in the workspace root or specify the path.")
        return None
    
    entries = []
    try:
        with open(log_file, "r") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line))
    except Exception as e:
        print(f" Failed to read log file: {e}")
        return None
    
    if not entries:
        print(" No log entries found.")
        return None
    
    # extract latencies
    model_lats = np.array([e["model_latency"] for e in entries])
    explanation_lats = np.array([e["explanation_latency"] for e in entries])
    total_lats = np.array([e["total_latency"] for e in entries])
    text_lengths = np.array([e["text_length"] for e in entries])
    
    # compute statistics
    stats = {
        "analysis_timestamp": datetime.now().isoformat(),
        "total_samples": len(entries),
        "date_range": {
            "first": entries[0]["timestamp"],
            "last": entries[-1]["timestamp"],
        },
        "model_prediction": {
            "mean": float(np.mean(model_lats)),
            "std": float(np.std(model_lats)),
            "median": float(np.median(model_lats)),
            "min": float(np.min(model_lats)),
            "max": float(np.max(model_lats)),
            "p95": float(np.percentile(model_lats, 95)),
        },
        "explanation_generation": {
            "mean": float(np.mean(explanation_lats)),
            "std": float(np.std(explanation_lats)),
            "median": float(np.median(explanation_lats)),
            "min": float(np.min(explanation_lats)),
            "max": float(np.max(explanation_lats)),
            "p95": float(np.percentile(explanation_lats, 95)),
        },
        "total_latency": {
            "mean": float(np.mean(total_lats)),
            "std": float(np.std(total_lats)),
            "median": float(np.median(total_lats)),
            "min": float(np.min(total_lats)),
            "max": float(np.max(total_lats)),
            "p95": float(np.percentile(total_lats, 95)),
        },
        "text_length": {
            "mean": float(np.mean(text_lengths)),
            "std": float(np.std(text_lengths)),
            "min": int(np.min(text_lengths)),
            "max": int(np.max(text_lengths)),
        }
    }
    
    return stats

# print statistics in readable format
def print_statistics(stats):
    """Print statistics in a readable format suitable for Table 8."""
    if not stats:
        return
    
    print("\n" + "="*70)
    print("LATENCY STATISTICS FOR TABLE 8")
    print("="*70)
    print(f"\nTotal Samples: {stats['total_samples']}")
    print(f"Date Range: {stats['date_range']['first']} to {stats['date_range']['last']}")
    print(f"\nText Length Statistics:")
    print(f"  Mean: {stats['text_length']['mean']:.0f} chars")
    print(f"  Range: {stats['text_length']['min']}-{stats['text_length']['max']} chars")
    print(f"\n{'Component':<25} {'Mean (s)':<12} {'Std (s)':<12} {'P95 (s)':<12}")
    print("-" * 65)
    
    for component, data in [
        ("Model Prediction", stats['model_prediction']),
        ("Explanation Generation", stats['explanation_generation']),
        ("Total Latency", stats['total_latency']),
    ]:
        print(f"{component:<25} {data['mean']:<12.4f} {data['std']:<12.4f} {data['p95']:<12.4f}")
    
    print("\n" + "="*70)
    print("MARKDOWN FORMAT FOR PAPER (Table 8):")
    print("="*70)
    print(f"\n| Component | Mean ± Std | P95 |")
    print("|---|---|---|")
    print(f"| Model Prediction | {stats['model_prediction']['mean']:.4f} ± {stats['model_prediction']['std']:.4f}s | {stats['model_prediction']['p95']:.4f}s |")
    print(f"| Explanation | {stats['explanation_generation']['mean']:.4f} ± {stats['explanation_generation']['std']:.4f}s | {stats['explanation_generation']['p95']:.4f}s |")
    print(f"| Total | {stats['total_latency']['mean']:.4f} ± {stats['total_latency']['std']:.4f}s | {stats['total_latency']['p95']:.4f}s |")
    print()

# remove outliers using IQR method
def remove_outliers(data):

    data = np.array(data)
    q1 = np.percentile(data, 25)
    q3 = np.percentile(data, 75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    cleaned = data[(data >= lower) & (data <= upper)]
    removed = len(data) - len(cleaned)
    return cleaned, removed, lower, upper

#compute and print statistics after removing outliers
def print_cleaned_statistics(log_file="latency_log.json"):

    if not os.path.exists(log_file):
        print(f" Log file {log_file} not found.")
        return
    
    entries = []
    try:
        with open(log_file, "r") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line))
    except Exception as e:
        print(f" Failed to read log file: {e}")
        return
    
    if not entries:
        print(" No log entries found.")
        return
    
    # extract latencies
    model_lats = [e["model_latency"] for e in entries]
    explanation_lats = [e["explanation_latency"] for e in entries]
    total_lats = [e["total_latency"] for e in entries]
    
    # remove outliers using IQR method
    model_clean, model_removed, m_lower, m_upper = remove_outliers(model_lats)
    expl_clean, expl_removed, e_lower, e_upper = remove_outliers(explanation_lats)
    total_clean, total_removed, t_lower, t_upper = remove_outliers(total_lats)
    
    print("\n" + "="*70)
    print("CLEANED STATISTICS (Outliers Removed via IQR Method)")
    print("="*70)
    
    print(f"\n{'Component':<25} {'Samples':<10} {'Removed':<10} {'Mean ± Std':<20}")
    print("-" * 70)
    
    for name, clean, removed in [
        ("Model Prediction", model_clean, model_removed),
        ("Explanation", expl_clean, expl_removed),
        ("Total", total_clean, total_removed)
    ]:
        mean_val = np.mean(clean)
        std_val = np.std(clean)
        print(f"{name:<25} {len(clean):<10} {removed:<10} {mean_val:.4f} ± {std_val:.4f}s")
    
    print("\n" + "="*70)
    print("DETAILED CLEANED STATISTICS")
    print("="*70)
    
    for name, clean, removed in [
        ("Model Prediction", model_clean, model_removed),
        ("Explanation", expl_clean, expl_removed),
        ("Total", total_clean, total_removed)
    ]:
        print(f"\n{name}:")
        print(f"  Mean:     {np.mean(clean):.4f}s ± {np.std(clean):.4f}s")
        print(f"  Median:   {np.median(clean):.4f}s")
        print(f"  P95:      {np.percentile(clean, 95):.4f}s")
        print(f"  Min/Max:  {np.min(clean):.4f}s / {np.max(clean):.4f}s")
        print(f"  Outliers: {removed} removed")
    
    print("\n" + "="*70)
    print("MARKDOWN FORMAT FOR CLEANED TABLE 8:")
    print("="*70)
    print(f"\n| Component | Mean ± Std | P95 | N (cleaned) |")
    print("|---|---|---|---|")
    print(f"| Model Prediction | {np.mean(model_clean):.4f} ± {np.std(model_clean):.4f}s | {np.percentile(model_clean, 95):.4f}s | {len(model_clean)} |")
    print(f"| Explanation | {np.mean(expl_clean):.4f} ± {np.std(expl_clean):.4f}s | {np.percentile(expl_clean, 95):.4f}s | {len(expl_clean)} |")
    print(f"| Total | {np.mean(total_clean):.4f} ± {np.std(total_clean):.4f}s | {np.percentile(total_clean, 95):.4f}s | {len(total_clean)} |")
    print()


if __name__ == "__main__":
    import sys
    
    # allow custom log path as command line argument
    log_file = sys.argv[1] if len(sys.argv) > 1 else "latency_log.json"
    
    print("\n Analyzing latency logs...")
    stats = analyze_latency_logs(log_file)
    
    if stats:
        print_statistics(stats)
        
        # save statistics to JSON
        output_file = "latency_stats.json"
        with open(output_file, "w") as f:
            json.dump(stats, f, indent=2)
        print(f"Statistics saved to {output_file}")
        
        # also compute and display cleaned statistics 
        print_cleaned_statistics(log_file)
    else:
        print("\n Could not compute statistics. Make sure you have at least one entry in latency_log.json")
