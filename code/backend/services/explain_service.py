# explanation wrapper

from explainability.explain_manager import explain
import numpy as np

#returns a list of token-score pairs for the frontend with class-specific scoring and direction labels
def generate_explanation(text, method="shap", predicted_class=None, top_k=10, include_llm_explanation=False):

    result = explain(text, method=method, top_k=top_k, include_llm_interpretation=include_llm_explanation)

    # convert SHAP numpy arrays to JSON-serializable floats
    # extract class-specific scores if available and predicted_class provided
    key_tokens = result.get("key_tokens", [])
    
    serializable_tokens = []
    for token, score in key_tokens:
        # skip empty or whitespace-only tokens
        if not token or not token.strip():
            continue
        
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
        
        # skip tokens with very low importance 
        # Use <= 0.002 to remove truly negligible signals while keeping meaningful tokens
        if abs(score) <= 0.002:
            continue
        
        # determine direction: which class this token votes for
        # if score is positive, it pushes toward  predicted and if negative, pushes away from predicted class.
        if score > 0:
            direction = "risk" if predicted_class == 1 else "safe"
        else:
            direction = "safe" if predicted_class == 1 else "risk"
        
        serializable_tokens.append({
            "token": token,
            "score": round(abs(score), 4),  # store absolute value for display
            "direction": direction  # "risk" or "safe"
        })
    
    # return both tokens and LLM interpretation if available
    return {
        "tokens": serializable_tokens,
        "llm_interpretation": result.get("llm_interpretation")
    }