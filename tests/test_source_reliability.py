
from research.source_reliability import classify_source


def test_source_reliability():

    print("\nTEST 1: Official company website")

    result = classify_source(
        "https://techflow.in/careers",
        "techflow.in"
    )

    print(result)

    assert result["source_category"] == "official"
    assert result["reliability_score"] == 1.00

    print("Official source test passed!")

    print("\nTEST 2: News publication")

    result = classify_source(
        "https://www.reuters.com/technology/company-news"
    )

    print(result)

    assert result["source_category"] == "news"
    assert result["reliability_score"] == 0.85

    print("News source test passed!")

    print("\nTEST 3: Job portal")

    result = classify_source(
        "https://www.linkedin.com/jobs/view/12345"
    )

    print(result)

    assert result["source_category"] == "job_portal"
    assert result["reliability_score"] == 0.80

    print("Job portal test passed!")

    print("\nTEST 4: Unknown website")

    result = classify_source(None)

    print(result)

    assert result["source_category"] == "unknown"
    assert result["reliability_score"] == 0.40

    print("Unknown source test passed!")

    print("\nAll source reliability tests passed!")


if __name__ == "__main__":
    test_source_reliability()
