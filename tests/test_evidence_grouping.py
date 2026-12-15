
from storage.evidence_repository import group_evidence_rows


def test_evidence_grouping():

    sample_rows = [
        {
            "evidence_id": "evidence-001",
            "company_id": "company-001",
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": "TechFlow is hiring sales representatives.",
            "confidence_score": 0.9,
            "confidence_level": "high",
            "freshness_status": "fresh",
            "days_old": 5,
            "reliability_score": 0.9,
            "source_category": "company_website",
            "quality_score": 0.9,
            "quality_level": "high",
            "source_id": "source-001",
            "source_url": "https://example.com/news-1",
            "source_domain": "example.com",
            "supporting_text": "TechFlow announced sales hiring."
        },
        {
            "evidence_id": "evidence-001",
            "company_id": "company-001",
            "company_domain": "techflow.in",
            "evidence_type": "sales_hiring",
            "evidence_text": "TechFlow is hiring sales representatives.",
            "confidence_score": 0.9,
            "confidence_level": "high",
            "freshness_status": "fresh",
            "days_old": 5,
            "reliability_score": 0.9,
            "source_category": "company_website",
            "quality_score": 0.9,
            "quality_level": "high",
            "source_id": "source-002",
            "source_url": "https://example.com/news-2",
            "source_domain": "example.com",
            "supporting_text": "TechFlow is expanding its sales team."
        }
    ]

    grouped = group_evidence_rows(sample_rows)

    assert len(grouped) == 1
    assert grouped[0]["id"] == "evidence-001"
    assert len(grouped[0]["sources"]) == 2

    print("Evidence grouping test passed!")
    print("Unique evidence claims:", len(grouped))
    print("Supporting sources:", len(grouped[0]["sources"]))


if __name__ == "__main__":
    test_evidence_grouping()
