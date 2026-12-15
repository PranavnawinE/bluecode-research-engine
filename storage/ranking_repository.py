
from storage.supabase_client import get_supabase_client


def create_ranking_run(icp_id):

    supabase = get_supabase_client()

    response = (
        supabase.table("ranking_runs")
        .insert({
            "icp_id": icp_id
        })
        .execute()
    )

    return response.data[0]["id"]


def save_company_score(run_id, company_id, icp_fit_score):

    supabase = get_supabase_client()

    score_data = {
        "run_id": run_id,
        "company_id": company_id,
        "icp_fit_score": icp_fit_score,
        "explanation": {
            "stage": "initial_company_filter",
            "status": "shortlisted"
                if icp_fit_score >= 60
                else "rejected"
        }
    }

    response = (
        supabase.table("company_scores")
        .insert(score_data)
        .execute()
    )

    return response.data
