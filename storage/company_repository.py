
from storage.supabase_client import get_supabase_client


def save_company(company_data):
    """
    Insert a new company or update an existing company
    using its domain as the unique identifier.
    """

    supabase = get_supabase_client()

    response = (
        supabase
        .table("companies")
        .upsert(
            company_data,
            on_conflict="domain"
        )
        .execute()
    )

    return response.data


def get_company_by_domain(domain):
    """
    Retrieve one company using its domain.
    """

    supabase = get_supabase_client()

    response = (
        supabase
        .table("companies")
        .select("*")
        .eq("domain", domain)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]


def get_companies_by_domains(domains):
    """
    Retrieve multiple companies using their domains.
    """

    if not domains:
        return []

    supabase = get_supabase_client()

    response = (
        supabase
        .table("companies")
        .select("*")
        .in_("domain", domains)
        .execute()
    )

    return response.data
