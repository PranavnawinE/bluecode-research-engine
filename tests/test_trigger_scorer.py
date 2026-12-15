
from research.trigger_scorer import calculate_trigger_score


def test_sales_hiring_trigger():
    icp = {
        "criteria": {
            "target_signals": [
                "sales_hiring",
                "business_expansion"
            ],
            "keywords": [
                "sales automation",
                "sales development representatives",
                "CRM",
                "sales expansion"
            ]
        }
    }

    evidence = {
        "evidence_type": "sales_hiring",
        "evidence_text": (
            "The company is hiring five Sales Development "
            "Representatives to expand its sales team."
        ),
        "quality_score": 0.90
    }

    result = calculate_trigger_score(evidence, icp)

    print("\nTRIGGER SCORING RESULT")
    print(result)

    assert result["status"] == "scored"
    assert 0 <= result["trigger_score"] <= 100
    assert result["base_strength"] == 90
    assert result["evidence_quality"] == 0.90

    print("\nSales hiring test passed!")


def test_funding_trigger_for_different_icps():

    evidence = {
        "evidence_type": "company_funding",
        "evidence_text": (
            "The company raised 10 million dollars "
            "in Series A funding."
        ),
        "quality_score": 0.90
    }

    sales_icp = {
        "criteria": {
            "target_signals": ["sales_hiring", "business_expansion"],
            "keywords": ["sales automation", "sales development"]
        }
    }

    finance_icp = {
        "criteria": {
            "target_signals": ["company_funding"],
            "keywords": ["funding", "financial management", "cash flow"]
        }
    }

    sales_result = calculate_trigger_score(evidence, sales_icp)
    finance_result = calculate_trigger_score(evidence, finance_icp)

    print("\nFUNDING TRIGGER COMPARISON")
    print("Sales automation ICP:", sales_result)
    print("Financial management ICP:", finance_result)

    assert finance_result["trigger_score"] > sales_result["trigger_score"]

    print("\nICP comparison test passed!")


if __name__ == "__main__":
    test_sales_hiring_trigger()
    test_funding_trigger_for_different_icps()
