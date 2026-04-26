# request/response models

from pydantic import BaseModel
from typing import List, Optional, Tuple


class TextRequest(BaseModel):
    text: str
    use_sections: Optional[bool] = False


class SectionResult(BaseModel):
    text: str
    prediction: str
    confidence: float


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    assessment_level: str                  # <-- changed from risk_level
    important_tokens: List[Tuple[str, float]]
    sections: Optional[List[dict]] = None