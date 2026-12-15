def calculate_relevance(evidence, icp):

    criteria = icp.get("criteria", {})

    # 1. Get target signals and keywords.
    target_signals = criteria.get("target_signals", [])
    keywords = criteria.get("keywords", [])

    evidence_type = evidence.get("signal_type", "")
    evidence_text = evidence.get("evidence_text", "").lower()

    # 2. Calculate signal match.
    signal_score = 0

    if evidence_type in target_signals:
        signal_score = 50

    # 3. Calculate keyword match.
    matched_keywords = [
        keyword for keyword in keywords
        if keyword.lower() in evidence_text
    ]

    keyword_score = min(len(matched_keywords) * 10, 50)

    # 4. Calculate total relevance.
    relevance_score = signal_score + keyword_score

    # 5. Classify relevance.
    if relevance_score >= 70:
        relevance_level = "high"

    elif relevance_score >= 40:
        relevance_level = "medium"

    else:
        relevance_level = "low"

    return {
        "relevance_score": relevance_score,
        "relevance_level": relevance_level,
        "matched_keywords": matched_keywords,
        "signal_matched": evidence_type in target_signals
    }