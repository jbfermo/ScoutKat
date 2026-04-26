#model path + device config

import torch
from pathlib import Path

# project root (spwork/)
BASE_DIR = Path(__file__).resolve().parent.parent

# models
DISTILBERT_MODEL_PATH = (
    BASE_DIR / "models" / "distilbert" / "final_model"
)

BERT_BASE_MODEL_PATH = (
    BASE_DIR / "models" / "bert_base" / "final_model"
)

# device configuration
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# classification threshold
RISK_THRESHOLD = 0.5

# tokenizer configuration (consistent across all uses)
TOKENIZER_CONFIG = {
    "return_tensors": "pt",
    "truncation": True,
    "padding": True,
    "max_length": 512,
}

# shorter tokenizer config for explain_manager (different max_length for SHAP stability)
TOKENIZER_CONFIG_EXPLAIN = {
    "padding": "max_length",
    "truncation": True,
    "max_length": 128,
    "return_tensors": "pt",
}
