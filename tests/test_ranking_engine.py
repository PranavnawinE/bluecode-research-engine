
from ranking.ranking_engine import (
    calculate_company_scores,
    rank_companies
)


def get_sample_data():

    companies = [
        {
            "id": "company-1",
            "name": "TechFlow",
            "domain": "techflow.in",
            "industry": "SaaS",
            "country": "India",
            "employee_count": 120
        },
        {
            "id": "company-2",
            "name": "CloudMatrix",
            "domain": "cloudmatrix.in",
            "industry": "Technology",
            "country": "India",
            "employee_count": 80
        },
        {
            "id": "company-3",
            "name": "GrowthPilot",
            "domain": "growthpilot.in",
            "industry": "Marketing",
            "country": "USA",
            "employee_count": 25
        }
    ]

    
    icp = {
        "criteria": {
            "industry": ["SaaS", "Technology"],
            "country": ["India"],
            "employee_min": 50,
            "employee_max": 200,
            "target_signals": [
                "sales_hiring",
                "business_expansion"
            ],
            "keywords": [
                "sales automation",
                "sales development representatives",
                "CRM",
                "sales team"
            ]
        }
    }


    evidence_records = [
        {
            "id": "evidence-1",
            "company_id": "company-1",
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": (
                "TechFlow is hiring sales development "
                "representatives to expand its sales team. "
                "TechFlow is also evaluating sales automation "
                "platforms and has allocated budget for a new solution."
            ),
            "quality_score": 0.90,
            "sources": []
        },
        {
            "id": "evidence-2",
            "company_id": "company-1",
            "company_domain": "techflow.in",
            "evidence_type": "business_expansion",
            "evidence_text": (
                "TechFlow is expanding its business "
                "operations in India."
            ),
            "quality_score": 0.85,
            "sources": []
        },
        {
            "id": "evidence-3",
            "company_id": "company-2",
            "company_domain": "cloudmatrix.in",
            "evidence_type": "technology_adoption",
            "evidence_text": (
                "CloudMatrix is adopting new cloud "
                "technology platforms."
            ),
            "quality_score": 0.80,
            "sources": []
        }
    ]

    return companies, icp, evidence_records


def test_ranking_engine():

    companies, icp, evidence_records = get_sample_data()

    results = calculate_company_scores(
        companies,
        icp,
        evidence_records
    )

    assert len(results) == 3
    # Verify that buying intent is integrated correctly.
    techflow = next(
        company for company in results
        if company["company_domain"] == "techflow.in"
    )

    assert techflow["scores"]["intent_score"] > 0

    # Verify that the relevant company ranks first.
    assert results[0]["company_domain"] == "techflow.in"

    for company in results:
        assert 0 <= company["final_score"] <= 100

        assert "icp_fit_score" in company["scores"]
        assert "trigger_score" in company["scores"]
        assert "signal_score" in company["scores"]
        assert "intent_score" in company["scores"]
        assert "evidence_quality_score" in company["scores"]

    # Results must be sorted from highest to lowest.
    scores = [company["final_score"] for company in results]
    assert scores == sorted(scores, reverse=True)

    print("\nCOMPANY RANKING RESULTS")

    for position, company in enumerate(results, start=1):
        print(f"\nRank: {position}")
        print("Company:", company["company_name"])
        print("Domain:", company["company_domain"])
        print("Final score:", company["final_score"])
        print("Component scores:", company["scores"])
        print("Evidence count:", company["evidence_count"])

    print("\nRanking engine test passed!")


def test_top_200_limit():

    companies, icp, evidence_records = get_sample_data()

    results = rank_companies(
        companies,
        icp,
        evidence_records,
        top_n=2
    )

    assert len(results) == 2

    print("\nTop-N selection test passed!")


def test_company_without_evidence():

    companies, icp, evidence_records = get_sample_data()

    results = calculate_company_scores(
        companies,
        icp,
        evidence_records
    )

    growthpilot = next(
        company for company in results
        if company["company_domain"] == "growthpilot.in"
    )

    assert growthpilot["evidence_count"] == 0
    assert growthpilot["scores"]["trigger_score"] == 0
    assert growthpilot["scores"]["signal_score"] == 0
    assert growthpilot["scores"]["intent_score"] == 0

    print("\nCompany without evidence test passed!")


def test_shared_corpus_in_ranking_engine():

    companies, icp, evidence_records = get_sample_data()

    # Use all sample evidence as the fixed shared corpus.
    shared_corpus = evidence_records.copy()

    # First ranking run: TechFlow only.
    techflow = [
        company for company in companies
        if company["domain"] == "techflow.in"
    ]

    techflow_evidence = [
        evidence for evidence in evidence_records
        if evidence["company_domain"] == "techflow.in"
    ]

    results_one = calculate_company_scores(
        techflow,
        icp,
        techflow_evidence,
        bm25_corpus=shared_corpus
    )

    # Second ranking run: TechFlow and CloudMatrix.
    two_companies = [
        company for company in companies
        if company["domain"] in [
            "techflow.in",
            "cloudmatrix.in"
        ]
    ]

    two_company_evidence = [
        evidence for evidence in evidence_records
        if evidence["company_domain"] in [
            "techflow.in",
            "cloudmatrix.in"
        ]
    ]

    results_two = calculate_company_scores(
        two_companies,
        icp,
        two_company_evidence,
        bm25_corpus=shared_corpus
    )

    techflow_one = results_one[0]["scores"]["signal_score"]

    techflow_two = next(
        item["scores"]["signal_score"]
        for item in results_two
        if item["company_domain"] == "techflow.in"
    )

    print("\nRANKING ENGINE SHARED CORPUS TEST")
    print("TechFlow signal score, first run:", techflow_one)
    print("TechFlow signal score, second run:", techflow_two)

    assert techflow_one == techflow_two

    print("\nRanking engine shared corpus test passed!")


def test_intent_score_not_diluted_by_unrelated_evidence():

    companies, icp, evidence_records = get_sample_data()

    results = calculate_company_scores(
        companies,
        icp,
        evidence_records
    )

    techflow = next(
        company for company in results
        if company["company_domain"] == "techflow.in"
    )

    # First evidence has 55 raw intent points
    # and 80 ICP relevance points.
    # Its final evidence-level intent score is 44.
    #
    # The second evidence has no buying-intent indicators.
    # It must not reduce the strongest evidence score.

    assert techflow["scores"]["intent_score"] == 44.0

    print("\nIntent aggregation test passed!")



if __name__ == "__main__":
    test_ranking_engine()
    test_top_200_limit()
    test_company_without_evidence()
    test_shared_corpus_in_ranking_engine()
    test_intent_score_not_diluted_by_unrelated_evidence()
