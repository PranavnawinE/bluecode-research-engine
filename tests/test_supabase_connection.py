
from storage.supabase_client import get_supabase_client


def test_supabase_connection():

    print("Connecting to Supabase...")

    supabase = get_supabase_client()

    # Read a small sample from our companies table
    response = (
        supabase
        .table("companies")
        .select("id")
        .limit(1)
        .execute()
    )

    print("Supabase connection successful!")
    print("Companies table is accessible.")
    print("Records returned:", len(response.data))


if __name__ == "__main__":
    test_supabase_connection()
