# prediction logic

import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

from backend.config import DISTILBERT_MODEL_PATH, device, RISK_THRESHOLD

# Load model once (important for performance)
tokenizer = DistilBertTokenizer.from_pretrained(DISTILBERT_MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(DISTILBERT_MODEL_PATH)

model.to(device)
model.eval()


def predict_text(text: str):
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    ).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)

    # Return the confidence for the predicted class, not just index [1]
    predicted_class = torch.argmax(probs, dim=1).item()
    confidence = probs[0][predicted_class].item()
    
    label = "risk" if predicted_class == 1 else "safe"

    return label, float(confidence)
