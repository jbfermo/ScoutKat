# explanation wrapper

from explainability.explain_manager import explain
import numpy as np


def generate_explanation(text, method="shap", top_k=10):
    """
    Returns a list of token-score pairs for the frontend.
    """
    result = explain(text, method=method, top_k=top_k)

    # Convert SHAP numpy arrays to JSON-serializable floats
    key_tokens = result.get("key_tokens", [])
    
    serializable_tokens = []
    for token, score in key_tokens:
        # Handle numpy arrays (SHAP returns arrays for multi-class)
        if isinstance(score, np.ndarray):
            # Sum absolute values across classes for overall importance
            score = float(np.sum(np.abs(score)))
        else:
            score = float(score)
        
        serializable_tokens.append((token, round(score, 4)))
    
    return serializable_tokens