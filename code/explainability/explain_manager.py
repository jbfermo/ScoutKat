# explain_manager.py

import time
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification

from explainability.lime_module import explain_with_lime
from explainability.shap_module import create_shap_explainer, explain_with_shap


# ==========================================
# CONFIG
# ==========================================

#MODEL_PATH = "./final_model"  
MODEL_PATH = f"models/distilbert/final_model"
# Example:
# "models/distilbert/final_model"
# "models/bert/final_model"

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ==========================================
# LOAD MODEL ONCE
# ==========================================
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.to(device)
model.eval()

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)


# ==========================================
# SHARED PREDICTION FUNCTION
# ==========================================
def predict_proba(texts):
    #Convert SHAP numpy arrays to Python list
    if isinstance(texts, np.ndarray):
        texts = texts.tolist()

    # If single string
    if isinstance(texts, str):
        texts = [texts]

    # Ensure everything is string
    texts = [str(t) for t in texts]

    inputs = tokenizer(
        texts,
        padding=True,
        truncation=True,
        max_length=128,
        return_tensors="pt"
    ).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)

    return probs.cpu().numpy()

# ==========================================
# CREATE SHAP EXPLAINER ONCE
# ==========================================
shap_explainer = create_shap_explainer(predict_proba, tokenizer)


# ==========================================
# PREDICT LABEL
# ==========================================
def predict_label(text):
    """
    Predicts class label and confidence for single text.
    """

    probs = predict_proba([text])[0]

    predicted_class = int(np.argmax(probs))
    confidence = float(probs[predicted_class])

    return predicted_class, confidence


# ==========================================
# MAIN EXPLAIN FUNCTION
# ==========================================
def explain(text, method="shap", top_k=10):
    """
    Unified explanation interface.

    Args:
        text (str): Input text.
        method (str): "shap" or "lime"
        top_k (int): Number of important tokens to return.

    Returns:
        dict: Prediction + explanation + latency
    """

    start_time = time.time()

    label, confidence = predict_label(text)

    if method == "shap":
        # Create a new tokenizer and explainer for each call to avoid concurrency issues
        local_tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        local_explainer = create_shap_explainer(predict_proba, local_tokenizer)
        tokens = explain_with_shap(text, local_explainer, top_k)
    elif method == "lime":
        tokens = explain_with_lime(text, predict_proba, top_k)
    else:
        raise ValueError("Method must be 'shap' or 'lime'")

    latency = time.time() - start_time

    return {
        "prediction": "risk" if label == 1 else "safe",
        "confidence": round(confidence, 4),
        "explanation_method": method,
        "key_tokens": tokens,
        "latency_sec": round(latency, 4)
    }

# -----------------------------
# Optional: Pretty print
# -----------------------------
def print_explanation(result):
    print(f"Prediction: {result['prediction']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Method: {result['explanation_method'].upper()}")
    print(f"Latency (s): {result['latency_sec']}")
    print("\nKey Tokens:\nToken\tImportance")
    for token, score in result['key_tokens']:
        # If score is array (SHAP), convert to scalar
        if isinstance(score, np.ndarray):
            score = float(np.sum(np.abs(score)))  # or use score[result_class] for directional
        print(f"{token}\t{round(score,4)}")