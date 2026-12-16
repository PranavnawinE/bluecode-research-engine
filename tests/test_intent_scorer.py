
from research.intent_scorer import calculate_intent_score


def test_icp_aware_buying_intent():

    evidence_records = [
        {
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": (
                "The company is evaluating new sales automation "
                "platforms and has allocated budget for sales "
                "automation implementation."
            )
        },
        {
            "company_domain": "cloudmatrix.in",
            "evidence_type": "business_expansion",
            "evidence_text": (
                "The company is expanding its international "
                "business development team."
            )
        }
    ]

    # ICP 1: Sales automation startup
    sales_icp = {
        "criteria": {
            "target_signals": ["sales_hiring"],
            "keywords": [
                "sales automation",
                "sales platform"
            ]
        }
    }

    # ICP 2: Financial management startup
    finance_icp = {
        "criteria": {
            "target_signals": ["company_funding"],
            "keywords": [
                "financial management",
                "accounting software"
            ]
        }
    }

    sales_results = calculate_intent_score(
        evidence_records,
        sales_icp
    )

    finance_results = calculate_intent_score(
        evidence_records,
        finance_icp
    )

    print("\nICP-AWARE BUYING INTENT RESULTS")

    print("\nTechFlow:")
    print("Sales automation ICP:", sales_results[0])
    print("Financial management ICP:", finance_results[0])

    print("\nCloudMatrix:")
    print("Sales automation ICP:", sales_results[1])

    # Sales automation ICP should find stronger relevance.
    assert (
        sales_results[0]["intent_score"]
        > finance_results[0]["intent_score"]
    )

    # CloudMatrix has no explicit buying-intent indicators.
    assert sales_results[1]["intent_score"] == 0

    print("\nAll ICP-aware intent tests passed!")


def test_reject_negated_buying_intent():

    evidence = [{
        "evidence_type": "sales_hiring",
        "evidence_text": (
            "We are not evaluating sales automation vendors."
        )
    }]

    icp = {
        "criteria": {
            "target_signals": ["sales_hiring"],
            "keywords": ["sales automation"]
        }
    }

    result = calculate_intent_score(evidence, icp)[0]

    assert result["raw_intent_score"] == 0
    assert result["intent_score"] == 0
    assert result["matched_indicators"] == []


def test_reject_historical_buying_intent():

    evidence = [{
        "evidence_type": "sales_hiring",
        "evidence_text": (
            "We were comparing sales automation vendors last year."
        )
    }]

    icp = {
        "criteria": {
            "target_signals": ["sales_hiring"],
            "keywords": ["sales automation"]
        }
    }

    result = calculate_intent_score(evidence, icp)[0]

    assert result["raw_intent_score"] == 0
    assert result["intent_score"] == 0


def test_reject_hypothetical_buying_intent():

    evidence = [{
        "evidence_type": "sales_hiring",
        "evidence_text": (
            "We may be evaluating sales automation vendors."
        )
    }]

    icp = {
        "criteria": {
            "target_signals": ["sales_hiring"],
            "keywords": ["sales automation"]
        }
    }

    result = calculate_intent_score(evidence, icp)[0]

    assert result["raw_intent_score"] == 0
    assert result["intent_score"] == 0


def test_retain_current_positive_buying_intent():

    evidence = [{
        "evidence_type": "sales_hiring",
        "evidence_text": (
            "We are evaluating sales automation vendors."
        )
    }]

    icp = {
        "criteria": {
            "target_signals": ["sales_hiring"],
            "keywords": ["sales automation"]
        }
    }

    result = calculate_intent_score(evidence, icp)[0]

    assert result["raw_intent_score"] == 30
    assert result["intent_score"] > 0
    assert "vendor_evaluation" in result["matched_indicators"]


if __name__ == "__main__":
    test_icp_aware_buying_intent()
    test_reject_negated_buying_intent()
    test_reject_historical_buying_intent()
    test_reject_hypothetical_buying_intent()
    test_retain_current_positive_buying_intent()
    test_negated_vendor_evaluation_does_not_suppress_approved_budget()
    test_historical_activity_does_not_suppress_current_activity()
    test_negation_only_affects_its_own_intent_category()
    test_hypothetical_implementation_does_not_suppress_current_budget()

    print("\nAll buying-intent context tests passed!")
