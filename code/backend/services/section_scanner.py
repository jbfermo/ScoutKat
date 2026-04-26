#optional smart scanning

from typing import List
from backend.services.model_service import predict_text


def split_into_sections(text: str, min_length: int = 40) -> List[str]:
    paragraphs = text.split("\n")
    return [p.strip() for p in paragraphs if len(p.strip()) > min_length]


def analyze_sections(text: str):
    sections = split_into_sections(text)

    results = []
    for section in sections:
        label, confidence = predict_text(section)
        results.append({
            "text": section[:200],  # shorten for response
            "prediction": label,
            "confidence": confidence
        })

    return results
