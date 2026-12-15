
from models.signal_classifier import classify_text


def test_sales_hiring_classification():
    text = """
    TechFlow is hiring five Sales Development
    Representatives to expand its sales team.
    """

    results = classify_text(text)

    assert len(results) == 5

    print("\nClassification results:")

    for item in results:
        print(item["signal_type"], item["score"])


if __name__ == "__main__":
    test_sales_hiring_classification()
