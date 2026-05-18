# request/response models

from pydantic import BaseModel, Field
from typing import List, Optional, Tuple


class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Text to classify (1-5000 chars)")
    use_sections: Optional[bool] = False
    include_llm_explanation: Optional[bool] = False


class SectionResult(BaseModel):
    text: str
    prediction: str
    confidence: float


class TokenItem(BaseModel):
    """Represents an important token with its SHAP score and direction"""
    token: str
    score: float
    direction: str  # "risk" or "safe" - shows which class this token supports


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    assessment_level: str                 
    important_tokens: List[TokenItem]
    sections: Optional[List[dict]] = None
    llm_interpretation: Optional[str] = None
    latency: Optional[float] = None  