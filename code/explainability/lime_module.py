# lime_module.py

from lime.lime_text import LimeTextExplainer


def explain_with_lime(text, predict_proba, top_k=10):
    """
    Generates LIME explanation for a single text input.

    Args:
        text (str): Input text.
        predict_proba (function): Function that returns model probabilities.
        top_k (int): Number of important tokens to return.

    Returns:
        list: Top contributing tokens with weights.
    """

    explainer = LimeTextExplainer(class_names=["safe", "risk"])

    explanation = explainer.explain_instance(
        text,
        predict_proba,
        num_features=top_k
    )

    return explanation.as_list()
