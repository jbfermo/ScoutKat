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
import logging

# basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

router = APIRouter()

# rate limiting: 50 requests per minute per IP
@router.post("/predict", response_model=PredictionResponse)
@limiter.limit("50/minute")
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
        important_tokens = generate_explanation(cleaned_text, predicted_class=predicted_class_idx)
        explanation_latency = time.time() - explanation_start_time

        # section scanning (optional) with DoS protection
        section_results = None
        if body.use_sections:
            section_results = analyze_sections(cleaned_text, max_sections=50)

        total_latency = time.time() - start_time
        
        # log all latencies
        logging.info(f"Latency breakdown - Model: {model_prediction_latency:.4f}s, "
                     f"Explanation: {explanation_latency:.4f}s, Total: {total_latency:.4f}s")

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
            latency=round(total_latency, 4)
        )
    
    except ValueError as e:
        logging.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=422, detail="Invalid input")
    except Exception as e:
        logging.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail="Server error")