#API endpoint

from fastapi import APIRouter, HTTPException, Request
from backend.rate_limiter import limiter
from backend.schemas import TextRequest, PredictionResponse
from backend.utils.text_cleaner import clean_text
from backend.services.model_service import predict_text
from backend.services.explain_service import generate_explanation
from backend.services.section_scanner import analyze_sections
from backend.utils.risk_utils import categorize_risk
from backend.utils.latency_logger import latency_logger
import time

router = APIRouter()

# rate limiting: 100 requests per minute per IP
@router.post("/predict", response_model=PredictionResponse)
@limiter.limit("100/minute")
def predict(request: Request, body: TextRequest):

    try:
        start_time = time.time()
        
        cleaned_text = clean_text(body.text)

        # model prediction
        model_start_time = time.time()
        label, confidence = predict_text(cleaned_text)
        model_prediction_latency = time.time() - model_start_time

        # confidence to risk level mapping
        assessment_level = categorize_risk(label, confidence)

        # explanation with class-specific scoring (0="safe", 1="risk")
        explanation_start_time = time.time()
        predicted_class_idx = 1 if label == "risk" else 0
        explanation_result = generate_explanation(
            cleaned_text, 
            predicted_class=predicted_class_idx,
            include_llm_explanation=body.include_llm_explanation
        )
        important_tokens = explanation_result["tokens"]
        llm_interpretation = explanation_result.get("llm_interpretation")
        explanation_latency = time.time() - explanation_start_time

        # section scanning (optional) with DoS protection
        section_results = None
        if body.use_sections:
            section_results = analyze_sections(cleaned_text, max_sections=50)

        total_latency = time.time() - start_time
        
        # log latency metrics for stats
        latency_logger.log_prediction(
            model_latency=model_prediction_latency,
            explanation_latency=explanation_latency,
            total_latency=total_latency,
            text_length=len(body.text),
            label=label,
            confidence=confidence
        )

        return PredictionResponse(
            prediction=label,
            confidence=confidence,
            assessment_level=assessment_level,
            important_tokens=important_tokens,
            sections=section_results,
            llm_interpretation=llm_interpretation,
            latency=round(total_latency, 4)
        )
    
    except ValueError as e:
        raise HTTPException(status_code=422, detail="Invalid input")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Server error")