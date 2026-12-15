def calculate_evidence_quality(evidence):

    # 1. Convert freshness status into a score.
    freshness_scores = {
        "fresh": 1.0,
        "aging": 0.6,
        "expired": 0.0
    }

    freshness_status = evidence.get("freshness_status")

    freshness_score = freshness_scores.get(
        freshness_status
    )

    # 2. Get source reliability.
    reliability_score = evidence.get("reliability_score")

    # 3. Get evidence confidence.
    confidence_score = evidence.get("confidence_score")

    # 4. Define component weights.
    weights = {
        "freshness": 0.30,
        "reliability": 0.35,
        "confidence": 0.35
    }

    # 5. Collect available scores.
    components = []

    if freshness_score is not None:
        components.append(
            (freshness_score, weights["freshness"])
        )

    if reliability_score is not None:
        components.append(
            (reliability_score, weights["reliability"])
        )

    if confidence_score is not None:
        components.append(
            (confidence_score, weights["confidence"])
        )

    if not components:
        return {
            "quality_score": 0.0,
            "quality_level": "unknown"
        }

    # 6. Calculate weighted average.
    total_weight = sum(weight for _, weight in components)

    quality_score = sum(
        score * weight
        for score, weight in components
    ) / total_weight

    quality_score = round(quality_score, 3)

    # 7. Classify overall quality.
    if quality_score >= 0.75:
        quality_level = "high"

    elif quality_score >= 0.50:
        quality_level = "medium"

    else:
        quality_level = "low"

    return {
        "quality_score": quality_score,
        "quality_level": quality_level
    }