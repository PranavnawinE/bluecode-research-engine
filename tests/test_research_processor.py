
from research.research_processor import process_webpage


def test_research_processor():

    original_page = {
        "company_domain": "techflow.in",
        "url": "https://example.com/techflow/processor-test-5",
        "title": "TechFlow Hiring Announcement",
        "published_date": "2026-12-01",
        "content": (
            "TechFlow Solutions is hiring eight "
            "Sales Development Representatives."
        )
    }

    print("\nTEST 1: New webpage")

    first = process_webpage(original_page)

    print("Result:", first)

    assert first["status"] in ["new_source", "changed"]
    assert first["evidence_saved"] > 0

    print("\nTEST 2: Unchanged webpage")

    second = process_webpage(original_page)

    print("Result:", second)

    assert second["status"] == "unchanged"
    assert second["evidence_saved"] == 0

    print("\nTEST 3: Changed webpage")

    updated_page = {
        **original_page,
        "content": (
            "TechFlow Solutions is hiring twelve "
            "Sales Development Representatives."
        )
    }

    third = process_webpage(updated_page)

    print("Result:", third)

    assert third["status"] == "changed"
    assert third["evidence_saved"] > 0

    assert first["source_id"] == second["source_id"]
    assert second["source_id"] == third["source_id"]

    print("\nAll research processor tests passed!")


if __name__ == "__main__":
    test_research_processor()
