"""Latency logging utility for tracking model and explanation performance."""

import json
import os
from datetime import datetime
from pathlib import Path


class LatencyLogger:
    """Logs latency metrics to a JSON file for batch analysis."""
    
    def __init__(self, log_file="latency_log.json"):
        self.log_file = log_file
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
    
    def log_prediction(self, model_latency, explanation_latency, 
                       total_latency, text_length, label=None, confidence=None):
        """Log a prediction with its latencies.
        
        Args:
            model_latency: Time taken by model prediction (seconds)
            explanation_latency: Time taken by explanation generation (seconds)
            total_latency: Total time for the full prediction pipeline (seconds)
            text_length: Length of the input text
            label: Predicted label (optional)
            confidence: Confidence score (optional)
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "model_latency": round(model_latency, 6),
            "explanation_latency": round(explanation_latency, 6),
            "total_latency": round(total_latency, 6),
            "text_length": text_length,
        }
        
        if label is not None:
            log_entry["label"] = label
        if confidence is not None:
            log_entry["confidence"] = round(confidence, 4)
        
        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            print(f"Failed to log latency: {e}")
    
    @staticmethod
    def compute_statistics(log_file="latency_log.json"):
        """Compute statistics from accumulated latency logs.
        
        Returns:
            dict: Statistics for model_latency, explanation_latency, and total_latency
        """
        import numpy as np
        
        if not os.path.exists(log_file):
            print(f"Log file {log_file} not found.")
            return None
        
        entries = []
        try:
            with open(log_file, "r") as f:
                for line in f:
                    if line.strip():
                        entries.append(json.loads(line))
        except Exception as e:
            print(f"Failed to read log file: {e}")
            return None
        
        if not entries:
            print("No log entries found.")
            return None
        
        model_lats = [e["model_latency"] for e in entries]
        explanation_lats = [e["explanation_latency"] for e in entries]
        total_lats = [e["total_latency"] for e in entries]
        text_lengths = [e["text_length"] for e in entries]
        
        stats = {
            "total_samples": len(entries),
            "model": {
                "mean": float(np.mean(model_lats)),
                "std": float(np.std(model_lats)),
                "min": float(np.min(model_lats)),
                "max": float(np.max(model_lats)),
            },
            "explanation": {
                "mean": float(np.mean(explanation_lats)),
                "std": float(np.std(explanation_lats)),
                "min": float(np.min(explanation_lats)),
                "max": float(np.max(explanation_lats)),
            },
            "total": {
                "mean": float(np.mean(total_lats)),
                "std": float(np.std(total_lats)),
                "min": float(np.min(total_lats)),
                "max": float(np.max(total_lats)),
            },
            "text_length": {
                "mean": float(np.mean(text_lengths)),
                "std": float(np.std(text_lengths)),
                "min": int(np.min(text_lengths)),
                "max": int(np.max(text_lengths)),
            }
        }
        
        return stats


# Create a global logger instance
latency_logger = LatencyLogger()
