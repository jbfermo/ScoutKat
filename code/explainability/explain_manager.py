# explain_manager.py

import time
import torch
import numpy as np
import pandas as pd
import os
from threading import RLock
import logging
from explainability.shap_module import create_shap_explainer, explain_with_shap
from explainability.llm_interpreter import get_llm_interpreter

# import shared model from backend services (avoid double loading)
from backend.services.model_service import model, tokenizer, device
from backend.config import TOKENIZER_CONFIG_EXPLAIN

# lock to serialize tokenizer/model/SHAP access across threads
_shap_lock = RLock()


# load background data for SHAP baseline
def load_background_data(train_csv="data/processed/train.csv", num_samples=20):
    try:
        df = pd.read_csv(train_csv)
        # sample up to num_samples for efficiency
        background_texts = df["text"].sample(n=min(num_samples, len(df)), random_state=42).tolist()
        return background_texts
    except Exception as e:
        logging.warning(f"Could not load background data: {e}. Using None.")
        return None


# predict function for SHAP
def predict_proba(texts):
    #convert SHAP numpy arrays to Python list
    if isinstance(texts, np.ndarray):
        texts = texts.tolist()

    # if single string
    if isinstance(texts, str):
        texts = [texts]

    # make sure everything is string
    texts = [str(t) for t in texts]

    # serialize tokenizer + model access to avoid race conditions in the tokenizer + keep SHAP consistent
    with _shap_lock:
        inputs = tokenizer(texts, **TOKENIZER_CONFIG_EXPLAIN).to(device)

        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1)

    return probs.cpu().numpy()


# create SHAP explainer with background data for better baseline
background_texts = load_background_data()
shap_explainer = create_shap_explainer(predict_proba, tokenizer, background_texts=background_texts)


# predict label for predicting class and label confidence for single text
def predict_label(text):

    probs = predict_proba([text])[0]

    predicted_class = int(np.argmax(probs))
    confidence = float(probs[predicted_class])

    return predicted_class, confidence


# main explain function that returns dict with prediction, confidence, key tokens, and latency
def explain(text, method="shap", top_k=10, include_llm_interpretation=False):

    start_time = time.time()

    label, confidence = predict_label(text)

    if method == "shap":
        # reuse global explainer but wrap SHAP call in the same lock used
        # for prediction to make SHAP's internal state thread-safe.
        tokens = explain_with_shap(
            text,
            shap_explainer,
            predicted_class=label,
            top_k=top_k,
            tokenizer_lock=_shap_lock,
        )
    else:
        raise ValueError("Method must be 'shap'. LIME support has been removed.")

    result = {
        "prediction": "risk" if label == 1 else "safe",
        "confidence": round(confidence, 4),
        "explanation_method": method,
        "key_tokens": tokens,
        "latency_sec": round(time.time() - start_time, 4)
    }

    # optional: Add LLM interpretation if requested
    if include_llm_interpretation:
        logging.info("LLM Interpretation requested - generating explanation...")
        llm = get_llm_interpreter()
        
        # convert tokens to new format with direction labels for LLM
        predicted_class_idx = 1 if label == "risk" else 0
        formatted_tokens = []
        for token, score in tokens:
            # determine direction based on sign and predicted class
            if score > 0:
                direction = "risk" if predicted_class_idx == 1 else "safe"
            else:
                direction = "safe" if predicted_class_idx == 1 else "risk"
            
            formatted_tokens.append({
                "token": token,
                "score": abs(score),
                "direction": direction
            })
        
        interpretation = llm.interpret_shap_results(
            text,
            formatted_tokens,
            result["prediction"],
            result["confidence"]
        )
        if interpretation:
            result["llm_interpretation"] = interpretation
            result["latency_sec"] = round(time.time() - start_time, 4)  # Update with LLM time
            logging.info(f"LLM Interpretation generated in {result['latency_sec']}s")
        else:
            logging.warning("LLM Interpretation requested but not available")
    else:
        logging.debug("LLM Interpretation not requested")

    return result