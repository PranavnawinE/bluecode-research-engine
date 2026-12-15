from storage.supabase_client import get_supabase_client


def get_icp(icp_id):

    supabase = get_supabase_client()

    response = (
        supabase.table("icps")
        .select("*")
        .eq("id", icp_id)
        .single()
        .execute()
    )

    return response.data


def get_icp_by_name(name):

    supabase = get_supabase_client()

    response = (
        supabase.table("icps")
        .select("*")
        .eq("name", name)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]