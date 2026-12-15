
from datetime import datetime, timedelta, timezone

from research.freshness import calculate_freshness


def get_past_date(days):
    date = datetime.now(timezone.utc) - timedelta(days=days)
    return date.isoformat()


def test_freshness():

    print("\nTEST 1: Fresh evidence (10 days old)")

    result = calculate_freshness(get_past_date(10))

    print(result)

    assert result["freshness_status"] == "fresh"
    assert result["days_old"] == 10

    print("Fresh evidence test passed!")

    print("\nTEST 2: Aging evidence (45 days old)")

    result = calculate_freshness(get_past_date(45))

    print(result)

    assert result["freshness_status"] == "aging"
    assert result["days_old"] == 45

    print("Aging evidence test passed!")

    print("\nTEST 3: Expired evidence (120 days old)")

    result = calculate_freshness(get_past_date(120))

    print(result)

    assert result["freshness_status"] == "expired"
    assert result["days_old"] == 120

    print("Expired evidence test passed!")

    print("\nTEST 4: Missing publication date")

    result = calculate_freshness(None)

    print(result)

    assert result["freshness_status"] == "unknown"
    assert result["days_old"] is None

    print("Unknown freshness test passed!")

    print("\nAll freshness tests passed!")


if __name__ == "__main__":
    test_freshness()
