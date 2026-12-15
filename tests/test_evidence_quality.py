from research.evidence_quality import calculate_evidence_quality


def test_high_quality_evidence():

    evidence = {
        "freshness_status": "fresh",
        "reliability_score": 0.90,
        "confidence_score": 0.90
    }

    result = calculate_evidence_quality(evidence)

    print("\nTEST 1: High quality evidence")
    print(result)

    assert result["quality_score"] == 0.93
    assert result["quality_level"] == "high"


def test_medium_quality_evidence():

    evidence = {
        "freshness_status": "aging",
        "reliability_score": 0.60,
        "confidence_score": 0.55
    }

    result = calculate_evidence_quality(evidence)

    print("\nTEST 2: Medium quality evidence")
    print(result)

    assert result["quality_level"] == "medium"


def test_low_quality_evidence():

    evidence = {
        "freshness_status": "expired",
        "reliability_score": 0.30,
        "confidence_score": 0.30
    }

    result = calculate_evidence_quality(evidence)

    print("\nTEST 3: Low quality evidence")
    print(result)

    assert result["quality_level"] == "low"


def test_missing_freshness():

    evidence = {
        "freshness_status": "unknown",
        "reliability_score": 0.80,
        "confidence_score": 0.80
    }

    result = calculate_evidence_quality(evidence)

    print("\nTEST 4: Missing freshness")
    print(result)

    assert result["quality_score"] == 0.80
    assert result["quality_level"] == "high"


def test_empty_evidence():

    evidence = {}

    result = calculate_evidence_quality(evidence)

    print("\nTEST 5: Empty evidence")
    print(result)

    assert result["quality_score"] == 0.0
    assert result["quality_level"] == "unknown"


if __name__ == "__main__":

    test_high_quality_evidence()
    test_medium_quality_evidence()
    test_low_quality_evidence()
    test_missing_freshness()
    test_empty_evidence()

    print("\nAll evidence quality tests passed!")