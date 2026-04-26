import re

#cleaning text by collapsing whitespace and stripping edges
def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text) 
    return text.strip()
