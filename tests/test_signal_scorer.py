from research.signal_scorer import calculate_hybrid_signal_scores
from research.signal_scorer import calculate_semantic_scores
from research.signal_scorer import calculate_bm25_scores


def test_bm25_signal_scoring():

    # ICP for a sales automation startup
    icp = {
        "criteria": {
            "target_signals": [
                "sales_hiring",
                "business_expansion",
                "technology_adoption"
            ],
            "keywords": [
                "sales automation",
                "CRM",
                "sales development representatives",
                "sales team"
            ]
        }
    }

    # Evidence from three different companies
    evidence_records = [
        {
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": (
                "TechFlow is hiring five Sales Development "
                "Representatives to expand its sales team."
            )
        },
        {
            "company_domain": "cloudmatrix.in",
            "evidence_type": "business_expansion",
            "evidence_text": (
                "CloudMatrix is expanding into Southeast Asian "
                "markets and building an international team."
            )
        },
        {
            "company_domain": "growthpilot.in",
            "evidence_type": "product_growth",
            "evidence_text": (
                "GrowthPilot provides software products "
                "to business customers."
            )
        }
    ]

    results = calculate_bm25_scores(evidence_records, icp)

    print("\nBM25 SIGNAL SCORING RESULTS")

    for result in results:
        company = evidence_records[result["index"]]["company_domain"]

        print(
            company,
            "| Raw score:", result["bm25_raw_score"],
            "| Normalized score:", result["bm25_score"]
        )

    assert len(results) == 3

    for result in results:
        assert 0 <= result["bm25_score"] <= 100

    print("\nBM25 test passed!")


def test_semantic_signal_scoring():

    icp = {
        "criteria": {
            "target_signals": [
                "sales_hiring",
                "business_expansion"
            ],
            "keywords": [
                "expanding sales teams",
                "sales automation",
                "business development"
            ]
        }
    }

    evidence_records = [
        {
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": (
                "The company is recruiting additional "
                "business development representatives."
            )
        },
        {
            "company_domain": "cloudmatrix.in",
            "evidence_type": "business_expansion",
            "evidence_text": (
                "The company is entering Southeast Asian "
                "markets and expanding internationally."
            )
        },
        {
            "company_domain": "growthpilot.in",
            "evidence_type": "product_growth",
            "evidence_text": (
                "The company provides software products "
                "to business customers."
            )
        }
    ]

    results = calculate_semantic_scores(evidence_records, icp)

    print("\nSEMANTIC SIMILARITY RESULTS")

    for result in results:
        company = evidence_records[result["index"]]["company_domain"]

        print(
            company,
            "| Semantic score:",
            result["semantic_score"]
        )

    assert len(results) == 3

    for result in results:
        assert 0 <= result["semantic_score"] <= 100

    print("\nSemantic similarity test passed!")


def test_hybrid_signal_scoring():

    icp = {
        "criteria": {
            "target_signals": [
                "sales_hiring",
                "business_expansion",
                "technology_adoption"
            ],
            "keywords": [
                "sales automation",
                "CRM",
                "sales development representatives",
                "sales team"
            ]
        }
    }

    evidence_records = [
        {
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": (
                "TechFlow is hiring five Sales Development "
                "Representatives to expand its sales team."
            )
        },
        {
            "company_domain": "cloudmatrix.in",
            "evidence_type": "business_expansion",
            "evidence_text": (
                "CloudMatrix is expanding into Southeast Asian "
                "markets and building an international team."
            )
        },
        {
            "company_domain": "growthpilot.in",
            "evidence_type": "product_growth",
            "evidence_text": (
                "GrowthPilot provides software products "
                "to business customers."
            )
        }
    ]

    results = calculate_hybrid_signal_scores(evidence_records, icp)

    print("\nHYBRID SIGNAL SCORING RESULTS")

    for result in results:
        company = evidence_records[result["index"]]["company_domain"]

        print("\nCompany:", company)
        print("BM25:", result["bm25_score"])
        print("Semantic:", result["semantic_score"])
        print("ICP relevance:", result["icp_relevance"])
        print("Hybrid score:", result["hybrid_signal_score"])

    assert len(results) == 3

    for result in results:
        assert 0 <= result["hybrid_signal_score"] <= 100

    print("\nHybrid signal test passed!")


if __name__ == "__main__":
    test_bm25_signal_scoring()
    test_semantic_signal_scoring()
    test_hybrid_signal_scoring()
