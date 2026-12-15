
from storage.company_repository import save_company


def test_save_company():

    company = {
        "name": "TechFlow Solutions",
        "domain": "techflow.in",
        "country": "India",
        "industry": "Software Development",
        "employee_count": 120,
        "profile": {
            "source": "synthetic_test_data"
        }
    }

    result = save_company(company)

    print("\nCompany saved successfully!")

    for record in result:
        print("Company ID:", record["id"])
        print("Company Name:", record["name"])
        print("Domain:", record["domain"])


if __name__ == "__main__":
    test_save_company()
