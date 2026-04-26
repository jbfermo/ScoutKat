# risk_utils.py

def categorize_risk(label: str, confidence: float) -> str:
    """
    Maps model confidence to a human-readable risk level.
    For 'risk' predictions: Low/Medium/High Risk
    For 'safe' predictions: Low/Medium/High Confidence Safe
    """
    if label == "risk":
        if confidence < 0.6:
            return "Low Risk"
        elif confidence < 0.8:
            return "Medium Risk"
        else:
            return "High Risk"
    else:  # safe
        if confidence < 0.6:
            return "Low Confidence Safe"
        elif confidence < 0.8:
            return "Moderately Safe"
        else:
            return "Highly Safe"