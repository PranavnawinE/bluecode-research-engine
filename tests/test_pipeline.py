
import json

from research.pipeline import extract_validated_signals


def test_pipeline():

    with open(
        "data/mock_webpages.json",
        "r",
        encoding="utf-8"
    ) as file:
        webpage_data = json.load(file)

    results = extract_validated_signals(webpage_data)

    print("\nVALIDATED EVIDENCE RECORDS")
    print("=" * 50)

    for record in results:
        print("\nCompany:", record["company_domain"])
        print("Signal:", record["signal_type"])
        print("Evidence:", record["evidence_text"])
        print("Source:", record["source_url"])
        print("Status:", record["validation_status"])

    # Every returned record must have supporting evidence.
    assert len(results) > 0

    for record in results:
        assert record["evidence_text"]
        assert record["source_url"]
        assert record["validation_status"] == "accepted"

    # GrowthPilot should not produce validated signals
    # from its generic company description.
    growthpilot_results = [
        record for record in results
        if record["company_domain"] == "growthpilot.in"
    ]

    assert len(growthpilot_results) == 0

    print("\nPipeline test passed!")


if __name__ == "__main__":
    test_pipeline()
