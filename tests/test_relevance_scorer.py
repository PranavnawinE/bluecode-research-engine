from research.relevance_scorer import calculate_relevance


sample_icp = {
    "criteria": {
        "target_signals": [
            "sales_hiring",
            "technology_adoption",
            "business_expansion"
        ],
        "keywords": [
            "sales automation",
            "CRM",
            "sales development representatives",
            "sales expansion"
        ]
    }
}


def test_high_relevance():

    evidence = {
        "signal_type": "sales_hiring",
        "evidence_text": (
            "TechFlow is hiring Sales Development Representatives "
            "and adopting sales automation."
        )
    }

    result = calculate_relevance(evidence, sample_icp)

    print("\nTEST 1: High relevance")
    print(result)

    assert result["relevance_score"] == 70
    assert result["relevance_level"] == "high"


def test_medium_relevance():

    evidence = {
        "signal_type": "sales_hiring",
        "evidence_text": "The company is hiring new employees."
    }

    result = calculate_relevance(evidence, sample_icp)

    print("\nTEST 2: Medium relevance")
    print(result)

    assert result["relevance_score"] == 50
    assert result["relevance_level"] == "medium"


def test_low_relevance():

    evidence = {
        "signal_type": "funding",
        "evidence_text": "The company raised funding."
    }

    result = calculate_relevance(evidence, sample_icp)

    print("\nTEST 3: Low relevance")
    print(result)

    assert result["relevance_score"] == 0
    assert result["relevance_level"] == "low"


if __name__ == "__main__":

    test_high_relevance()
    test_medium_relevance()
    test_low_relevance()

    print("\nAll relevance scoring tests passed!")