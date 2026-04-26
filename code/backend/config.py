#model path + device config

import torch
from pathlib import Path

# Project root (spwork/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Models
DISTILBERT_MODEL_PATH = (
    BASE_DIR / "models" / "distilbert" / "final_model"
)

BERT_BASE_MODEL_PATH = (
    BASE_DIR / "models" / "bert_base" / "final_model"
)

# Device configuration
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Classification threshold
RISK_THRESHOLD = 0.5
