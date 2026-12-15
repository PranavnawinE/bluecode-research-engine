
from validation.evidence_validator import validate_evidence


def test_sales_hiring():
    text = "The company is hiring five Sales Development Representatives."

    result = validate_evidence(text, "sales_hiring")

    assert result["accepted"] is True
    assert "hiring" in result["evidence_text"].lower()


def test_company_funding():
    text = "The startup raised 10 million dollars in Series A funding."

    result = validate_evidence(text, "company_funding")

    assert result["accepted"] is True


def test_business_expansion():
    text = "The company is expanding into Southeast Asian markets."

    result = validate_evidence(text, "business_expansion")

    assert result["accepted"] is True


def test_reject_general_technology_description():
    text = "We provide CRM software to business customers."

    result = validate_evidence(text, "technology_adoption")

    assert result["accepted"] is False


def test_reject_general_product_description():
    text = "Our company provides products to improve customer experience."

    result = validate_evidence(text, "product_growth")

    assert result["accepted"] is False


def test_empty_content():
    result = validate_evidence("", "sales_hiring")

    assert result["accepted"] is False


if __name__ == "__main__":
    print("Running evidence validation tests...")

    test_sales_hiring()
    test_company_funding()
    test_business_expansion()
    test_reject_general_technology_description()
    test_reject_general_product_description()
    test_empty_content()

    print("All 6 evidence validation tests passed!")
