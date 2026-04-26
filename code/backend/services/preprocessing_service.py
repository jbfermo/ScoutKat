from backend.utils.text_cleaner import clean_text


def preprocess_text(text: str) -> str:
    return clean_text(text)
