# prediction logic

import torch
import time
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

from backend.config import DISTILBERT_MODEL_PATH, device, RISK_THRESHOLD, TOKENIZER_CONFIG

# load model once at startup (for perf) - shared across services
tokenizer = DistilBertTokenizer.from_pretrained(DISTILBERT_MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(DISTILBERT_MODEL_PATH)

model.to(device)
model.eval()

# export for use in other modules (like explain_manager)
__all__ = ['model', 'tokenizer', 'device', 'predict_text', 'predict_with_latency']

#tokenize text and run model inference.
def _tokenize_and_predict(text: str):
    inputs = tokenizer(text, **TOKENIZER_CONFIG).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)

    predicted_class = torch.argmax(probs, dim=1).item()
    confidence = probs[0][predicted_class].item()

    return predicted_class, confidence, probs

#predict label and confidence for input text. Returns "risk" or "safe" based on predicted class.
def predict_text(text: str):
    predicted_class, confidence, _ = _tokenize_and_predict(text)
    label = "risk" if predicted_class == 1 else "safe"
    return label, float(confidence)

#predict class and measure latency.
def predict_with_latency(text: str):
    start_time = time.time()
    predicted_class, _, _ = _tokenize_and_predict(text)
    latency = time.time() - start_time
    return predicted_class, latency