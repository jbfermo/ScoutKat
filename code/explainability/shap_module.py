# shap_module.py

import shap


def create_shap_explainer(predict_function, tokenizer):
    """
    Creates a SHAP explainer for text classification.
    """
    return shap.Explainer(
        predict_function,
        shap.maskers.Text(tokenizer)
    )


def explain_with_shap(text, explainer, top_k=10):
    """
    Generates SHAP explanation for a single text input.

    Args:
        text (str): Input text.
        explainer: Pre-created SHAP explainer.
        top_k (int): Number of important tokens to return.

    Returns:
        list: Top contributing tokens with SHAP scores.
    """

    shap_values = explainer([text])

    values = shap_values.values[0]
    tokens = shap_values.data[0]

    token_scores = list(zip(tokens, values))
    token_scores = sorted(token_scores, key=lambda x: abs(x[1]).max(), reverse=True)

    return token_scores[:top_k]
