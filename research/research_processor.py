from research.evidence_quality import calculate_evidence_quality
from research.evidence_confidence import calculate_evidence_confidence
from research.source_reliability import classify_source
from research.freshness import calculate_freshness
from research.pipeline import extract_validated_signals

from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence,
    supersede_all_active_evidence,
    finalize_research_source
)


def process_webpage(page):

    print("\nProcessing:", page["url"])

    # 1. Find company.
    company_id = get_company_id(page["company_domain"])

    # 2. Register or update the research source.
    source = save_research_source(page)

    print("Source status:", source["refresh_status"])

    # 3. Skip unchanged, successfully processed content.
    if not source["content_changed"]:
        print("Content unchanged. Skipping extraction.")

        return {
            "status": "unchanged",
            "source_id": source["id"],
            "evidence_saved": 0
        }

    new_content_hash = source["new_content_hash"]

    # 4. Extract and validate evidence.
    evidence_records = extract_validated_signals({
        "pages": [page]
    })

    saved_count = 0
    saved_evidence_ids = set()

    # 5. Calculate quality information and save new evidence.
    for evidence in evidence_records:

        freshness = calculate_freshness(
            evidence.get("published_date")
        )

        reliability = classify_source(
            evidence.get("source_url"),
            page.get("company_domain")
        )

        confidence = calculate_evidence_confidence(evidence)

        evidence["confidence_score"] = confidence["confidence_score"]
        evidence["confidence_level"] = confidence["confidence_level"]

        evidence["freshness_status"] = freshness["freshness_status"]
        evidence["days_old"] = freshness["days_old"]

        evidence["source_category"] = reliability["source_category"]
        evidence["reliability_score"] = reliability["reliability_score"]

        quality = calculate_evidence_quality(evidence)

        evidence["quality_score"] = quality["quality_score"]
        evidence["quality_level"] = quality["quality_level"]

        saved = save_evidence(
            company_id,
            source["id"],
            evidence
        )

        saved_evidence_ids.add(saved["id"])
        saved_count += 1

        print(
            "Saved evidence:",
            saved["evidence_type"],
            "| Freshness:", freshness["freshness_status"],
            "| Age:", freshness["days_old"],
            "| Source:", reliability["source_category"],
            "| Reliability:", reliability["reliability_score"]
        )

    # 6. Supersede old evidence only if new validated evidence exists.
    if saved_evidence_ids:

        superseded_ids = supersede_all_active_evidence(
            company_id,
            source["id"],
            keep_evidence_ids=saved_evidence_ids
        )

        print("Old evidence superseded:", len(superseded_ids))

    else:
        print(
            "No new validated evidence found. "
            "Previous evidence has been preserved."
        )

    # 7. Mark the source completed only after successful processing.
    finalize_research_source(
        source["id"],
        new_content_hash
    )

    print("Evidence records processed:", saved_count)

    return {
        "status": source["refresh_status"],
        "source_id": source["id"],
        "evidence_saved": saved_count,
        "old_evidence_superseded": (
            len(superseded_ids) if saved_evidence_ids else 0
        )
    }
