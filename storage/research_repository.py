from datetime import datetime, timezone
import hashlib
import re

from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse, urlunparse
from storage.supabase_client import get_supabase_client


def normalize_url(url):
    """Remove URL fragments and normalize the URL."""

    parsed = urlparse(url.strip())

    normalized = parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=parsed.netloc.lower(),
        path=parsed.path.rstrip("/")
    )

    return urlunparse(normalized)

def create_content_hash(content):
    """Generate a hash to identify webpage content."""

    normalized = re.sub(r"\s+", " ", content.strip())

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()
def create_evidence_fingerprint(signal_type, evidence_text, source_url=None):
    """Create a stable fingerprint for duplicate evidence."""

    normalized_text = re.sub(
        r"\s+", " ", evidence_text.strip().lower()
    )

    raw_value = (
        signal_type.strip().lower() + "|" +
        normalized_text
    )

    return hashlib.sha256(
        raw_value.encode("utf-8")
    ).hexdigest()

def get_company_id(domain):

    supabase = get_supabase_client()

    response = (
        supabase
        .table("companies")
        .select("id")
        .eq("domain", domain)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise ValueError(
            f"Company not found: {domain}"
        )

    return response.data[0]["id"]
def save_research_source(page, refresh_days=7):

    supabase = get_supabase_client()

    source_url = normalize_url(page["url"])
    source_domain = urlparse(source_url).netloc

    new_content_hash = create_content_hash(
        page.get("content", "")
    )

    now = datetime.now(timezone.utc)
    next_refresh = now + timedelta(days=refresh_days)

    timestamps = {
        "last_fetched_at": now.isoformat(),
        "next_refresh_at": next_refresh.isoformat()
    }

    existing_response = (
        supabase
        .table("research_sources")
        .select("*")
        .eq("canonical_url", source_url)
        .limit(1)
        .execute()
    )

    is_test_data = page.get("is_test_data", True)

    if not isinstance(is_test_data, bool):
        raise ValueError("is_test_data must be True or False.")

    source_data = {
        "canonical_url": source_url,
        "title": page.get("title"),
        "source_domain": source_domain,
        "published_at": page.get("published_date"),
        "research_status": "processing",
        "is_test_data": is_test_data,
        **timestamps
    }

    # Case 1: New webpage.
    if not existing_response.data:

        source_data["content_hash"] = None

        response = (
            supabase
            .table("research_sources")
            .insert(source_data)
            .execute()
        )

        if not response.data:
            raise RuntimeError("New research source was not saved.")

        return {
            **response.data[0],
            "content_changed": True,
            "new_content_hash": new_content_hash,
            "refresh_status": "new_source"
        }

    existing_source = existing_response.data[0]

    # Case 2: Existing webpage with successfully processed,
    # unchanged content.
    if (
        existing_source.get("content_hash") == new_content_hash
        and existing_source.get("research_status") == "completed"
    ):

        response = (
            supabase
            .table("research_sources")
            .update({
                **timestamps,
                "research_status": "completed"
            })
            .eq("id", existing_source["id"])
            .execute()
        )

        if not response.data:
            raise RuntimeError("Source fetch time was not updated.")

        return {
            **response.data[0],
            "content_changed": False,
            "refresh_status": "unchanged"
        }

    # Case 3: Existing webpage with changed content,
    # or a previously failed/incomplete processing attempt.
    # Preserve the old content_hash until processing succeeds.

    response = (
        supabase
        .table("research_sources")
        .update(source_data)
        .eq("id", existing_source["id"])
        .execute()
    )

    if not response.data:
        raise RuntimeError("Research source was not updated.")

    return {
        **response.data[0],
        "content_changed": True,
        "new_content_hash": new_content_hash,
        "refresh_status": "changed"
    }

def finalize_research_source(source_id, content_hash):

    supabase = get_supabase_client()

    response = (
        supabase
        .table("research_sources")
        .update({
            "content_hash": content_hash,
            "research_status": "completed"
        })
        .eq("id", source_id)
        .execute()
    )

    if not response.data:
        raise RuntimeError(
            "Research source could not be finalized."
        )

    return response.data[0]
def supersede_previous_evidence(company_id, source_id, signal_type):

    supabase = get_supabase_client()

    response = (
        supabase
        .table("evidence_items")
        .update({
            "status": "superseded",
            "superseded_at": datetime.now(timezone.utc).isoformat()
        })
        .eq("company_id", company_id)
        .eq("source_id", source_id)
        .eq("evidence_type", signal_type)
        .eq("status", "active")
        .execute()
    )

    return response.data








def save_evidence(company_id, source_id, evidence):

    supabase = get_supabase_client()

    evidence_text = evidence["evidence_text"]

    fingerprint = create_evidence_fingerprint(
        evidence["signal_type"],
        evidence_text
    )

    evidence_data = {
        "company_id": company_id,
        "source_id": source_id,
        "evidence_type": evidence["signal_type"],
        "description": evidence["description"],
        "evidence_text": evidence_text,
        "published_at": evidence.get("published_date"),
        "fingerprint": fingerprint,
        "status": "active",
        "freshness_status": evidence.get("freshness_status", "unknown"),
        "days_old": evidence.get("days_old"),
        "source_category": evidence.get("source_category", "unknown"),
        "reliability_score": evidence.get("reliability_score", 0.400),
        "confidence_score": evidence.get("confidence_score", 0.300),
        "confidence_level": evidence.get("confidence_level", "low"),
        "quality_score": evidence.get("quality_score", 0.0),
        "quality_level": evidence.get("quality_level", "unknown"),
        "metadata": {
            "source_url": evidence["source_url"],
            "source_title": evidence.get("source_title"),
            "matched_keywords": evidence.get("matched_keywords", []),
            "extraction_method": evidence.get("extraction_method"),
            "validation_status": evidence.get("validation_status")
        }
    }

    # Atomically insert the claim or retrieve the existing claim.
    claim_response = (
        supabase.table("evidence_items")
        .upsert(
            evidence_data,
            on_conflict="company_id,fingerprint",
            ignore_duplicates=True
        )
        .execute()
    )

    saved_evidence = (
        claim_response.data[0]
        if claim_response.data
        else None
    )

    # If another worker inserted the claim first,
    # retrieve that existing record.
    if saved_evidence is None:

        existing_response = (
            supabase.table("evidence_items")
            .select("*")
            .eq("company_id", company_id)
            .eq("fingerprint", fingerprint)
            .limit(1)
            .execute()
        )

        if not existing_response.data:
            raise RuntimeError(
                "Evidence could not be inserted or retrieved."
            )

        saved_evidence = existing_response.data[0]

    # Reactivate a previously superseded claim.
    if saved_evidence["status"] != "active":

        update_response = (
            supabase.table("evidence_items")
            .update({
                "status": "active",
                "superseded_at": None
            })
            .eq("id", saved_evidence["id"])
            .execute()
        )

        if not update_response.data:
            raise RuntimeError(
                "Existing evidence could not be reactivated."
            )

        saved_evidence = update_response.data[0]

    # Link the claim to its source.
    source_response = (
        supabase.table("evidence_sources")
        .upsert(
            {
                "evidence_id": saved_evidence["id"],
                "source_id": source_id,
                "supporting_text": evidence_text,
                "is_active": True,
                "superseded_at": None
            },
            on_conflict="evidence_id,source_id"
        )
        .execute()
    )

    if not source_response.data:
        raise RuntimeError(
            "Evidence-source relationship was not saved."
        )

    return saved_evidence




def supersede_all_active_evidence(
    company_id,
    source_id,
    keep_evidence_ids=None
):
    """
    Supersede old evidence relationships belonging to a source.

    Evidence saved during the current processing run is preserved.
    Evidence supported by another active source remains active.
    """

    supabase = get_supabase_client()

    keep_evidence_ids = set(keep_evidence_ids or [])

    now = datetime.now(timezone.utc).isoformat()

    # 1. Find active relationships belonging to this source.
    relationship_response = (
        supabase.table("evidence_sources")
        .select("evidence_id")
        .eq("source_id", source_id)
        .eq("is_active", True)
        .execute()
    )

    source_evidence_ids = {
        item["evidence_id"]
        for item in (relationship_response.data or [])
    }

    if not source_evidence_ids:
        return []

    # 2. Verify that these evidence records belong to this company.
    evidence_response = (
        supabase.table("evidence_items")
        .select("id")
        .eq("company_id", company_id)
        .in_("id", list(source_evidence_ids))
        .execute()
    )

    company_evidence_ids = {
        item["id"]
        for item in (evidence_response.data or [])
    }

    # 3. Exclude evidence saved during the current processing run.
    evidence_to_supersede = (
        company_evidence_ids - keep_evidence_ids
    )

    if not evidence_to_supersede:
        return []

    # 4. Deactivate only the old relationships for this source.
    relationship_update = (
        supabase.table("evidence_sources")
        .update({
            "is_active": False,
            "superseded_at": now
        })
        .eq("source_id", source_id)
        .eq("is_active", True)
        .in_("evidence_id", list(evidence_to_supersede))
        .execute()
    )

    affected_evidence_ids = {
        item["evidence_id"]
        for item in (relationship_update.data or [])
    }

    # 5. Supersede a claim only when no other active source remains.
    for evidence_id in affected_evidence_ids:

        remaining_sources = (
            supabase.table("evidence_sources")
            .select("id")
            .eq("evidence_id", evidence_id)
            .eq("is_active", True)
            .limit(1)
            .execute()
        )

        if not remaining_sources.data:

            supabase.table("evidence_items").update({
                "status": "superseded",
                "superseded_at": now
            }).eq(
                "id", evidence_id
            ).eq(
                "company_id", company_id
            ).eq(
                "status", "active"
            ).execute()

    return list(affected_evidence_ids)
