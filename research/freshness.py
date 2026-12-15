
from datetime import datetime, timezone


def calculate_freshness(published_at):

    # Missing publication date
    if not published_at:
        return {
            "freshness_status": "unknown",
            "days_old": None
        }

    try:
        # Convert the date into a datetime object.
        if isinstance(published_at, str):
            published_date = datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            )
        else:
            published_date = published_at

        # Treat dates without timezone information as UTC.
        if published_date.tzinfo is None:
            published_date = published_date.replace(
                tzinfo=timezone.utc
            )

        current_date = datetime.now(timezone.utc)

        days_old = (current_date - published_date).days

        if days_old < 0:
            return {
                "freshness_status": "unknown",
                "days_old": None
            }

        if days_old <= 30:
            status = "fresh"

        elif days_old <= 90:
            status = "aging"

        else:
            status = "expired"

        return {
            "freshness_status": status,
            "days_old": days_old
        }

    except (ValueError, TypeError):
        return {
            "freshness_status": "unknown",
            "days_old": None
        }
