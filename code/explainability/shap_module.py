import shap
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# creates SHAP explainer for classification of text
def create_shap_explainer(predict_function, tokenizer, background_texts=None):

    # use SHAP's default Text masker - it handles baseline estimation internally
    return shap.Explainer(
        predict_function,
        shap.maskers.Text(tokenizer)
    )

#generates SHAP explanations for single input text, returns list of important tokens with SHAP scores
def explain_with_shap(text, explainer, predicted_class=None, top_k=10, tokenizer_lock=None):


    # SHAP's internal state is not thread-safe, same lock is used as prediction to serialize calls that use the tokenizer/model
    if tokenizer_lock is not None:
        with tokenizer_lock:
            shap_values = explainer([text])
    else:
        shap_values = explainer([text])

    values = shap_values.values[0]
    tokens = shap_values.data[0]

    # for multi-class or array outputs, extract class-specific or aggregate scores
    if values.ndim > 1:  # Multi-class case
        if predicted_class is not None:
            # use class-specific scores for directional importance
            values = values[:, predicted_class]
        else:
            # sum absolute values across classes for overall importance
            values = values.sum(axis=1)
    
    token_scores = list(zip(tokens, values))
    token_scores = sorted(token_scores, key=lambda x: abs(x[1]), reverse=True)

    return token_scores[:top_k]
