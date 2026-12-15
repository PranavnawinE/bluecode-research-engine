
from functools import lru_cache
from transformers import pipeline

MODEL_NAME = "cross-encoder/nli-deberta-v3-xsmall"

SIGNAL_LABELS = [
    "sales team hiring",
    "company funding",
    "business expansion",
    "technology adoption",
    "product growth"
]


@lru_cache(maxsize=1)
def load_classifier():
    print("Loading Hugging Face model...")

    classifier = pipeline(
        "zero-shot-classification",
        model=MODEL_NAME,
        device=-1
    )

    print("Model loaded successfully!")
    return classifier


def classify_text(text):
    if not text or not text.strip():
        return []

    classifier = load_classifier()

    result = classifier(
        text,
        candidate_labels=SIGNAL_LABELS,
        multi_label=True
    )

    classifications = []

    for label, score in zip(
        result["labels"],
        result["scores"]
    ):
        classifications.append({
            "signal_type": label,
            "score": round(float(score), 4)
        })

    return classifications
