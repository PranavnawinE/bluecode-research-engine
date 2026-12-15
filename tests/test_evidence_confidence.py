
from research.evidence_confidence import calculate_evidence_confidence


def test_evidence_confidence():

    print("\nTEST 1: Strong evidence")

    evidence = {
        "evidence_text": (
            "TechFlow Solutions is hiring 12 Sales Development Representatives."
        ),
        "matched_keywords": ["hiring", "sales development representatives"]
    }

    result = calculate_evidence_confidence(evidence)
    print(result)

    assert result["confidence_score"] == 1.0
    assert result["confidence_level"] == "high"

    print("Strong evidence test passed!")

    print("\nTEST 2: Moderate evidence")

    evidence = {
        "evidence_text": "The company is hiring new employees.",
        "matched_keywords": []
    }

    result = calculate_evidence_confidence(evidence)
    print(result)

    assert result["confidence_score"] == 0.55
    assert result["confidence_level"] == "medium"

    print("Moderate evidence test passed!")

    print("\nTEST 3: Weak evidence")

    evidence = {
        "evidence_text": "TechFlow is growing rapidly.",
        "matched_keywords": []
    }

    result = calculate_evidence_confidence(evidence)
    print(result)

    assert result["confidence_score"] == 0.30
    assert result["confidence_level"] == "low"

    print("Weak evidence test passed!")

    print("\nTEST 4: Empty evidence")

    evidence = {
        "evidence_text": "",
        "matched_keywords": []
    }

    result = calculate_evidence_confidence(evidence)
    print(result)

    assert result["confidence_score"] == 0.0
    assert result["confidence_level"] == "low"

    print("Empty evidence test passed!")

    print("\nAll evidence confidence tests passed!")


if __name__ == "__main__":
    test_evidence_confidence()
