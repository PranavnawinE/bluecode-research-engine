from storage.supabase_client import get_supabase_client


def save_relevance(evidence_id, icp_id, relevance):

    supabase = get_supabase_client()

    relevance_data = {
        "evidence_id": evidence_id,
        "icp_id": icp_id,
        "relevance_score": relevance["relevance_score"],
        "relevance_level": relevance["relevance_level"],
        "matched_keywords": relevance["matched_keywords"],
        "signal_matched": relevance["signal_matched"]
    }

    response = (
        supabase.table("evidence_relevance")
        .upsert(
            relevance_data,
            on_conflict="evidence_id,icp_id"
        )
        .execute()
    )

    return response.data
    