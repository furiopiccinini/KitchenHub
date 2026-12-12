import re
import unicodedata


def normalize_ingredient_name(name: str) -> str:
    folded = unicodedata.normalize("NFKD", name.strip().lower())
    ascii_ish = "".join(ch for ch in folded if not unicodedata.combining(ch))
    collapsed = re.sub(r"\s+", " ", ascii_ish)
    return collapsed
