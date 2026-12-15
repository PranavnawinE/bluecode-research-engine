from storage.icp_repository import get_icp_by_name
from storage.evidence_repository import get_active_evidence
from storage.relevance_repository import save_relevance

from research.relevance_scorer import calculate_relevance


def evaluate_company_for_icp(company_domain, icp_name):

    print("\nEvaluating company:", company_domain)
    print("Using ICP:", icp_name)

    # 1. Retrieve ICP.
    icp = get_icp_by_name(icp_name)

    if not icp:
        raise ValueError("ICP not found.")

    # 2. Retrieve existing company evidence.
    evidence_records = get_active_evidence(company_domain)

    if not evidence_records:
        print("No active evidence found.")

        return {
            "company_domain": company_domain,
            "icp_id": icp["id"],
            "evaluated": 0,
            "results": []
        }

    results = []

    # 3. Evaluate every evidence record.
    for evidence in evidence_records:

        # Map database field to scorer field.
        scorer_input = {
            "signal_type": evidence["evidence_type"],
            "evidence_text": evidence.get("evidence_text", "")
        }

        relevance = calculate_relevance(
            scorer_input,
            icp
        )

        # 4. Save relevance to Supabase.
        saved = save_relevance(
            evidence["id"],
            icp["id"],
            relevance
        )

        result = {
            "evidence_id": evidence["id"],
            "relevance_score": relevance["relevance_score"],
            "relevance_level": relevance["relevance_level"],
            "matched_keywords": relevance["matched_keywords"],
            "signal_matched": relevance["signal_matched"]
        }

        results.append(result)

        print(
            "Evidence:", evidence["evidence_type"],
            "| Relevance:", relevance["relevance_score"],
            "| Level:", relevance["relevance_level"]
        )

    print("\nTotal evidence evaluated:", len(results))

    return {
        "company_domain": company_domain,
        "icp_id": icp["id"],
        "evaluated": len(results),
        "results": results
    }