#API endpoint

from fastapi import APIRouter
from backend.schemas import TextRequest, PredictionResponse
from backend.services.preprocessing_service import preprocess_text
from backend.services.model_service import predict_text
from backend.services.explain_service import generate_explanation
from backend.services.section_scanner import analyze_sections
from backend.utils.risk_utils import categorize_risk

router = APIRouter()


@router.post("/predict", response_model=PredictionResponse)
def predict(request: TextRequest):

    cleaned_text = preprocess_text(request.text)

    # Whole-text prediction
    label, confidence = predict_text(cleaned_text)

    # Map confidence to risk level
    assessment_level = categorize_risk(label, confidence)

    # Explanation
    important_tokens = generate_explanation(cleaned_text)

    # Optional section scanning
    section_results = None
    if request.use_sections:
        section_results = analyze_sections(cleaned_text)

    return PredictionResponse(
        prediction=label,
        confidence=confidence,
        assessment_level=assessment_level,      # <-- add this field
        important_tokens=important_tokens,
        sections=section_results
    )