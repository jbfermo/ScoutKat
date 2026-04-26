#optional smart scanning
#for processing and analyzing sections of input text (to break down into sections)
from typing import List
from backend.services.model_service import predict_text


def split_into_sections(text: str, min_length: int = 40) -> List[str]:
    paragraphs = text.split("\n")
    return [p.strip() for p in paragraphs if len(p.strip()) > min_length]

#  analyze text sections with DoS protection.
def analyze_sections(text: str, max_sections: int = 50):

    sections = split_into_sections(text)
    
    # limit number of sections to prevent DoS
    if len(sections) > max_sections:
        sections = sections[:max_sections]

    results = []
    for section in sections:
        label, confidence = predict_text(section)
        results.append({
            "text": section[:200],  # shortened for response
            "prediction": label,
            "confidence": confidence
        })

    return results
