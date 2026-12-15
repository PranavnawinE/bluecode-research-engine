
from storage.supabase_client import get_supabase_client


def group_evidence_rows(rows):

    evidence_map = {}

    for row in rows:

        evidence_id = row["evidence_id"]

        if evidence_id not in evidence_map:

            evidence_map[evidence_id] = {
                "id": evidence_id,
                "company_id": row["company_id"],
                "company_domain": row["company_domain"],
                "evidence_type": row["evidence_type"],
                "evidence_text": row["evidence_text"],
                "confidence_score": row["confidence_score"],
                "confidence_level": row["confidence_level"],
                "freshness_status": row["freshness_status"],
                "days_old": row["days_old"],
                "reliability_score": row["reliability_score"],
                "source_category": row["source_category"],
                "quality_score": row["quality_score"],
                "quality_level": row["quality_level"],
                "sources": []
            }

        evidence_map[evidence_id]["sources"].append({
            "source_id": row["source_id"],
            "source_url": row["source_url"],
            "source_domain": row["source_domain"],
            "supporting_text": row["supporting_text"]
        })

    return list(evidence_map.values())


def get_active_evidence(company_domain):

    supabase = get_supabase_client()

    response = (
        supabase.table("active_real_evidence_with_sources")
        .select("*")
        .eq("company_domain", company_domain)
        .execute()
    )

    return group_evidence_rows(response.data)


def get_all_active_evidence(page_size=1000):
    """
    Retrieve all active real evidence across companies.

    Pagination prevents a large evidence collection from
    being limited to a single database response.

    Evidence supported by multiple sources is grouped
    into one unique evidence record.
    """

    supabase = get_supabase_client()

    all_rows = []
    offset = 0

    while True:

        response = (
            supabase.table("active_real_evidence_with_sources")
            .select("*")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        rows = response.data or []

        all_rows.extend(rows)

        if len(rows) < page_size:
            break

        offset += page_size

    return group_evidence_rows(all_rows)


def get_active_evidence_for_domains(domains):
    """
    Retrieve active, real evidence for specific candidate companies.
    """

    if not domains:
        return []

    normalized_domains = list({
        domain.lower().strip()
        for domain in domains
        if domain
    })

    if not normalized_domains:
        return []

    supabase = get_supabase_client()

    response = (
        supabase.table("active_real_evidence_with_sources")
        .select("*")
        .in_("company_domain", normalized_domains)
        .execute()
    )

    return group_evidence_rows(response.data or [])


def get_all_active_test_evidence(page_size=1000):
    """
    Retrieve all active synthetic evidence across companies.
    Used only for testing retrieval and grouping.
    """

    supabase = get_supabase_client()

    all_rows = []
    offset = 0

    while True:

        response = (
            supabase.table("active_test_evidence_with_sources")
            .select("*")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        rows = response.data or []
        all_rows.extend(rows)

        if len(rows) < page_size:
            break

        offset += page_size

    return group_evidence_rows(all_rows)
