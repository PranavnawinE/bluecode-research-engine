
from research.signal_scorer import calculate_bm25_scores


def test_shared_corpus_consistency():

    icp = {
        "criteria": {
            "keywords": [
                "sales automation",
                "sales hiring",
                "CRM"
            ],
            "target_signals": [
                "sales_hiring"
            ]
        }
    }

    # Shared corpus containing evidence from multiple companies.
    shared_corpus = [
        {
            "id": "e1",
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": "Hiring sales development representatives."
        },
        {
            "id": "e2",
            "company_domain": "cloudmatrix.in",
            "evidence_type": "technology_adoption",
            "evidence_text": "Adopting cloud technology platforms."
        },
        {
            "id": "e3",
            "company_domain": "growthpilot.in",
            "evidence_type": "product_growth",
            "evidence_text": "Launching a new marketing product."
        },
        {
            "id": "e4",
            "company_domain": "salespro.in",
            "evidence_type": "sales_hiring",
            "evidence_text": "Expanding the sales team and hiring CRM specialists."
        }
    ]

    # First candidate batch contains TechFlow and CloudMatrix.
    batch_one = [
        shared_corpus[0],
        shared_corpus[1]
    ]

    # Second candidate batch contains TechFlow and GrowthPilot.
    batch_two = [
        shared_corpus[0],
        shared_corpus[2]
    ]

    scores_one = calculate_bm25_scores(
        batch_one,
        icp,
        bm25_corpus=shared_corpus
    )

    scores_two = calculate_bm25_scores(
        batch_two,
        icp,
        bm25_corpus=shared_corpus
    )

    # TechFlow must receive the same score in both batches.
    techflow_score_one = scores_one[0]["bm25_score"]
    techflow_score_two = scores_two[0]["bm25_score"]

    print("\nSHARED CORPUS CONSISTENCY RESULTS")
    print("TechFlow batch one:", techflow_score_one)
    print("TechFlow batch two:", techflow_score_two)
    print("Raw BM25 score:", scores_one[0]["bm25_raw_score"])
    print("All BM25 results:", scores_one)

    assert techflow_score_one == techflow_score_two
        # Verify candidate evidence absent from the shared corpus.
    unknown_candidate = {
        "id": "unknown-1",
        "company_domain": "unknown.in",
        "evidence_type": "sales_hiring",
        "evidence_text": "Hiring a large sales team."
    }

    try:
        calculate_bm25_scores(
            [unknown_candidate],
            icp,
            bm25_corpus=shared_corpus
        )
        raise AssertionError(
            "Expected ValueError for candidate missing from shared corpus"
        )
    except ValueError as error:
        print("Unknown candidate correctly rejected:", error)

    print("\nShared corpus consistency test passed!")


if __name__ == "__main__":
    test_shared_corpus_consistency()
