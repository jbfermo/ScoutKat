# explanation wrapper

from explainability.explain_manager import explain
import numpy as np
import logging

# configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

#returns a list of token-score pairs for the frontend with class-specific scoring
def generate_explanation(text, method="shap", predicted_class=None, top_k=10):

    result = explain(text, method=method, top_k=top_k)

    # convert SHAP numpy arrays to JSON-serializable floats
    # extract class-specific scores if available and predicted_class provided
    key_tokens = result.get("key_tokens", [])
    
    serializable_tokens = []
    for token, score in key_tokens:
        # for handling numpy arrays (SHAP returns arrays for multi-class)
        if isinstance(score, np.ndarray):
            # if predicted class provided, use class-specific score (directional)
            if predicted_class is not None and len(score.shape) > 0:
                try:
                    score = float(score[predicted_class]) if len(score) > predicted_class else float(np.sum(np.abs(score)))
                except (IndexError, TypeError):
                    # fallback to sum of absolute values
                    score = float(np.sum(np.abs(score)))
            else:
                # absolute values sum across classes for overall importance
                score = float(np.sum(np.abs(score)))
        else:
            score = float(score)
        
        serializable_tokens.append((token, round(score, 4)))
    
    return serializable_tokens