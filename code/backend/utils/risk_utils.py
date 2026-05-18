# risk_utils.py

# utility functions for risk categorization and mapping confidence to risk levels
def categorize_risk(label: str, confidence: float) -> str:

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