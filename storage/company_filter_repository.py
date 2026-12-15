from storage.company_filter_repository import save_discovered_companies
from storage.company_repository import save_company


def save_discovered_companies(companies, filter_result):

    saved_companies = []

    all_results = (
        filter_result["shortlisted"]
        + filter_result["rejected"]
    )

    for company in companies:

        # Save only fields supported by the companies table.
        company_data = {
            "name": company.get("name"),
            "domain": company["domain"],
            "industry": company.get("industry"),
            "country": company.get("country"),
            "employee_count": company.get("employee_count")
        }

        saved = save_company(company_data)

        if not saved:
            continue

        company_record = saved[0]

        fit_result = next(
            (
                item["fit"]
                for item in all_results
                if item["company"]["domain"] == company["domain"]
            ),
            None
        )

        saved_companies.append({
            "company_id": company_record["id"],
            "domain": company["domain"],
            "fit_score": fit_result["fit_score"] if fit_result else 0,
            "shortlisted": (
                fit_result["fit_score"] >= 60
                if fit_result else False
            )
        })

    return saved_companies
