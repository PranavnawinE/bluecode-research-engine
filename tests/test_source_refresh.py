
from storage.research_repository import (
    save_research_source,
    finalize_research_source
)


def test_source_refresh():

    original_page = {
        "url": "https://example.com/techflow/careers",
        "title": "Careers - TechFlow Solutions",
        "published_date": "2026-11-20",
        "content": (
            "TechFlow is hiring five Sales Development "
            "Representatives."
        )
    }

    print("\nTEST 1: First research")

    first = save_research_source(original_page)

    print("Status:", first["refresh_status"])
    print("Source ID:", first["id"])
    if first["content_changed"]:
        finalize_research_source(
            first["id"],
            first["new_content_hash"]
        )

    assert first["refresh_status"] in (
    "new_source",
    "unchanged",
    "changed"
)

    print("\nTEST 2: Same webpage, unchanged content")

    second = save_research_source(original_page)

    print("Status:", second["refresh_status"])
    print("Source ID:", second["id"])

    assert second["refresh_status"] == "unchanged"
    assert second["id"] == first["id"]

    print("\nTEST 3: Same webpage, changed content")

    updated_page = {
        **original_page,
        "content": (
            "TechFlow is hiring ten Sales Development "
            "Representatives to expand its sales team."
        )
    }

    third = save_research_source(updated_page)

    print("Status:", third["refresh_status"])
    print("Source ID:", third["id"])
    if third["content_changed"]:
        finalize_research_source(
            third["id"],
            third["new_content_hash"]
        )

    assert third["refresh_status"] == "changed"
    assert third["id"] == first["id"]

    print("\nAll source refresh tests passed!")


if __name__ == "__main__":
    test_source_refresh()
