# request/response models

from pydantic import BaseModel, Field
from typing import List, Optional, Tuple


class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to classify (1-5000 chars)")
    use_sections: Optional[bool] = False


class SectionResult(BaseModel):
    text: str
    prediction: str
    confidence: float


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    assessment_level: str                 
    important_tokens: List[Tuple[str, float]]
    sections: Optional[List[dict]] = None
    latency: Optional[float] = None  