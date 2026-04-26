# risk_utils.py
import re

def detect_pii(text):
    """
    Returns a list of detected PII types in the text.
    """
    pii_patterns = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "phone": r"\b(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "credit_card": r"\b(?:\d[ -]*?){13,16}\b",
        "ip_address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "name": r"\b([A-Z][a-z]+ [A-Z][a-z]+)\b",  # naive full name
        "address": r"\b\d{1,5} [A-Za-z0-9\s]{3,},? [A-Za-z\s]{2,}\b",  # naive US address
    }
    found = []
    for pii_type, pattern in pii_patterns.items():
        if re.search(pattern, text):
            found.append(pii_type)
    return found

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