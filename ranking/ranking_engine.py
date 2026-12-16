
from statistics import mean

from discovery.company_filter import calculate_company_fit
from research.trigger_scorer import calculate_trigger_score
from research.signal_scorer import calculate_hybrid_signal_scores
from research.intent_scorer import calculate_intent_score


# Initial weights. These will be calibrated using labelled data.
RANKING_WEIGHTS = {
    "icp_fit": 0.25,
    "trigger": 0.20,
    "signal": 0.20,
    "intent": 0.20,
    "evidence_quality": 0.15
}


def aggregate_top_scores(scores, limit=3):
    """
    Average the highest few evidence scores.

    This prevents companies with many evidence records
    from automatically receiving higher scores.
    """

    if not scores:
        return 0.0

    top_scores = sorted(scores, reverse=True)[:limit]

    return round(mean(top_scores), 2)


def aggregate_intent_scores(scores):
    """
    Retain the strongest evidence-level buying-intent score.

    Unrelated evidence with zero buying intent should not
    dilute a company's strongest validated intent evidence.

    This is a conservative initial aggregation strategy.
    Multiple independent buying events will be handled
    separately after event-level deduplication is verified.
    """

    if not scores:
        return 0.0

    return round(max(scores), 2)

def deduplicate_evidence(evidence_records):
    """
    Remove duplicate evidence while preserving all source references.
    """

    unique_records = {}

    for evidence in evidence_records:
        key = get_evidence_key(evidence)

        if key not in unique_records:
            unique_records[key] = evidence.copy()
            unique_records[key]["sources"] = list(
                evidence.get("sources", [])
            )
        else:
            existing_sources = unique_records[key].setdefault(
                "sources", []
            )

            existing_source_ids = {
                source.get("source_id")
                for source in existing_sources
            }

            for source in evidence.get("sources", []):
                source_id = source.get("source_id")

                if source_id not in existing_source_ids:
                    existing_sources.append(source)
                    existing_source_ids.add(source_id)

    return list(unique_records.values())

def get_evidence_key(evidence):
    if evidence.get("id") is not None:
        return evidence["id"]

    return (
        evidence.get("company_id"),
        evidence.get("company_domain"),
        evidence.get("evidence_type"),
        evidence.get("evidence_text")
    )

def calculate_company_scores(
    companies,
    icp,
    evidence_records,
    bm25_corpus=None
):
    """
    Calculate company-level ranking scores.

    The function does not access Supabase directly.
    It receives company profiles and evidence as inputs.
    """

    evidence_records = deduplicate_evidence(evidence_records)
    if bm25_corpus is not None:
        bm25_corpus = deduplicate_evidence(bm25_corpus)

    # Prepare evidence lookup by company ID and domain.
    evidence_by_company_id = {}
    evidence_by_domain = {}

    for evidence in evidence_records:

        company_id = evidence.get("company_id")
        company_domain = evidence.get("company_domain")

        if company_id:
            evidence_by_company_id.setdefault(company_id, []).append(evidence)

        if company_domain:
            normalized_domain = company_domain.strip().lower()

            evidence_by_domain.setdefault(
                normalized_domain, []
            ).append(evidence)

    # Calculate evidence-level scores across the shared corpus.
    if evidence_records:
        signal_results = calculate_hybrid_signal_scores(
            evidence_records,
            icp,
            bm25_corpus=bm25_corpus
        )

        intent_results = calculate_intent_score(
            evidence_records,
            icp
        )
    else:
        signal_results = []
        intent_results = []

    # Map calculated results back to evidence IDs.
    signal_by_evidence = {
        get_evidence_key(evidence_records[result["index"]]): result
        for result in signal_results
    }

    intent_by_evidence = {
        get_evidence_key(evidence_records[result["index"]]): result
        for result in intent_results
    }

    ranked_companies = []

    for company in companies:

        domain = (company.get("domain") or "").strip().lower()
        company_id = company.get("id")

        # Retrieve this company's unique evidence records.
        company_evidence = []
        seen_evidence_keys = set()

        matching_evidence = []

        if company_id is not None:
            matching_evidence.extend(
                evidence_by_company_id.get(company_id, [])
            )

        if domain:
            matching_evidence.extend(
                evidence_by_domain.get(domain, [])
            )

        for evidence in matching_evidence:
            evidence_key = get_evidence_key(evidence)

            if evidence_key not in seen_evidence_keys:
                seen_evidence_keys.add(evidence_key)
                company_evidence.append(evidence)

        # 1. ICP fit.
        fit_result = calculate_company_fit(company, icp)
        icp_fit_score = fit_result["fit_score"]

        trigger_scores = []
        signal_scores = []
        intent_scores = []
        quality_scores = []

        evidence_explanations = []

        for evidence in company_evidence:

            evidence_id = evidence.get("id")

            # 2. Trigger score.
            trigger_result = calculate_trigger_score(evidence, icp)
            trigger_scores.append(trigger_result["trigger_score"])

            # 3. Hybrid signal score.
            signal_key = get_evidence_key(evidence)

            signal_result = signal_by_evidence.get(signal_key, {})
            signal_scores.append(
                signal_result.get("hybrid_signal_score", 0)
            )

            # 4. Buying intent score.
            intent_result = intent_by_evidence.get(signal_key, {})
            intent_scores.append(
                intent_result.get("intent_score", 0)
            )

            # 5. Evidence quality.
            quality_score = evidence.get("quality_score")

            if quality_score is not None:
                quality_scores.append(
                    max(0.0, min(float(quality_score), 1.0)) * 100
                )

            evidence_explanations.append({
                "evidence_id": evidence_id,
                "evidence_type": evidence.get("evidence_type"),
                "evidence_text": evidence.get("evidence_text"),
                "trigger_score": trigger_result["trigger_score"],
                "signal_score": signal_result.get("hybrid_signal_score", 0),
                "intent_score": intent_result.get("intent_score", 0),
                "quality_score": (
                    round(float(quality_score) * 100, 2)
                    if quality_score is not None
                    else 0
                ),
                "sources": evidence.get("sources", [])
            })

        # Aggregate evidence-level scores.
        trigger_score = aggregate_top_scores(trigger_scores)
        signal_score = aggregate_top_scores(signal_scores)
        intent_score = aggregate_intent_scores(intent_scores)
        evidence_quality_score = aggregate_top_scores(quality_scores)

        # Calculate final company score.
        final_score = (
            icp_fit_score * RANKING_WEIGHTS["icp_fit"]
            + trigger_score * RANKING_WEIGHTS["trigger"]
            + signal_score * RANKING_WEIGHTS["signal"]
            + intent_score * RANKING_WEIGHTS["intent"]
            + evidence_quality_score * RANKING_WEIGHTS["evidence_quality"]
        )

        ranked_companies.append({
            "company_id": company_id,
            "company_domain": company.get("domain"),
            "company_name": company.get("name"),
            "final_score": round(final_score, 2),

            "scores": {
                "icp_fit_score": icp_fit_score,
                "trigger_score": trigger_score,
                "signal_score": signal_score,
                "intent_score": intent_score,
                "evidence_quality_score": evidence_quality_score
            },

            "fit_details": fit_result,
            "evidence_count": len(company_evidence),
            "has_evidence": len(company_evidence) > 0,
            "evidence": evidence_explanations
        })

    # Highest score first; domain provides deterministic tie-breaking.
    ranked_companies.sort(
        key=lambda item: (
            -item["final_score"],
            item["company_domain"] or ""
        )
    )

    return ranked_companies


def rank_companies(
    companies,
    icp,
    evidence_records,
    top_n=200,
    bm25_corpus=None
):
    """
    Return the highest-ranked companies from the entire
    eligible discovered-company pool.

    There is deliberately no hard ICP-fit cutoff here.
    """

    if top_n <= 0:
        raise ValueError("top_n must be greater than zero")

    ranked_companies = calculate_company_scores(
        companies,
        icp,
        evidence_records,
        bm25_corpus=bm25_corpus
    )
    return ranked_companies[:top_n]
