from research.icp_evaluation import evaluate_company_for_icp
from research.batch_processor import process_shortlisted_companies
from storage.ranking_repository import (
    create_ranking_run,
    save_company_score
)
from storage.company_filter_repository import save_discovered_companies
import json


from discovery.company_filter import (
    calculate_company_fit,
    filter_companies
)

from discovery.normalizer import normalize_companies
from storage.icp_repository import get_icp_by_name


# Load and normalize Hunter data.
with open("data/mock_hunter_response.json", "r", encoding="utf-8") as file:
    hunter_data = json.load(file)

companies = normalize_companies(hunter_data)
with open("data/mock_webpages.json", "r", encoding="utf-8") as file:
    webpage_data = json.load(file)


def test_missing_company_information():

    company = {
        "name": "Unknown Technologies",
        "domain": "unknown.in",
        "industry": None,
        "country": "India",
        "employee_count": None
    }

    icp = get_icp_by_name("B2B SaaS Sales Automation")

    result = calculate_company_fit(company, icp)

    print("\nTEST: Missing company information")
    print(result)

    assert result["fit_score"] == 30.0
    assert "industry" in result["missing_criteria"]
    assert "employee_count" in result["missing_criteria"]


def test_company_filter():

    icp = get_icp_by_name("B2B SaaS Sales Automation")

    assert icp is not None, "Sample ICP not found."

    result = filter_companies(companies, icp, minimum_score=60)
    # Deep research only shortlisted companies.
    research_result = process_shortlisted_companies(
        result["shortlisted"],
        webpage_data
    )

    print("\nDEEP RESEARCH RESULTS")
    print("Companies researched:", research_result["companies_researched"])
    print("Pages processed:", research_result["pages_processed"])
    # Evaluate researched companies against the ICP.
    print("\nICP RELEVANCE EVALUATION")

    for item in result["shortlisted"]:

        company_domain = item["company"]["domain"]

        evaluation = evaluate_company_for_icp(
            company_domain,
            "B2B SaaS Sales Automation"
        )

        print(
            "Company:", company_domain,
            "| Evidence evaluated:", evaluation["evaluated"]
        )
    saved_records = save_discovered_companies(
        companies,
        result
    )
    # Create a ranking run for this ICP.
    run_id = create_ranking_run(icp["id"])

    print("\nRANKING RUN CREATED:", run_id)
    # Save ICP fit scores for all discovered companies.
    for record in saved_records:

        save_company_score(
            run_id=run_id,
            company_id=record["company_id"],
            icp_fit_score=record["fit_score"]
        )

    print("Company scores saved:", len(saved_records))

    print("\nSUPABASE STORAGE RESULTS")

    for record in saved_records:
        print(
            record["domain"],
            "| Fit:", record["fit_score"],
            "| Shortlisted:", record["shortlisted"]
        )

    print("Total companies saved:", len(saved_records))

    assert len(saved_records) == len(companies)

    print("\nCOMPANY FILTER RESULTS")

    for item in result["shortlisted"]:
        company = item["company"]
        fit = item["fit"]

        print(
            company["name"],
            "| Fit:", fit["fit_score"],
            "| Matched:", fit["matched_criteria"]
        )

    print("\nTotal companies:", result["total_companies"])
    print("Shortlisted:", result["shortlisted_count"])
    print("Rejected:", result["rejected_count"])

    assert result["total_companies"] == len(companies)


if __name__ == "__main__":
    test_missing_company_information()
    test_company_filter()
    print("\nCompany filtering test passed!")
