from research.icp_evaluation import evaluate_company_for_icp


def test_icp_evaluation():

    result = evaluate_company_for_icp(
        company_domain="techflow.in",
        icp_name="B2B SaaS Sales Automation"
    )

    print("\nFINAL EVALUATION RESULT")
    print(result)

    assert result["company_domain"] == "techflow.in"
    assert result["evaluated"] == 0

    for item in result["results"]:
        assert 0 <= item["relevance_score"] <= 100

    print("\nTest passed: Synthetic evidence excluded successfully!")


if __name__ == "__main__":
    test_icp_evaluation()