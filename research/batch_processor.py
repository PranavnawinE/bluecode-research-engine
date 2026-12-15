
from research.research_processor import process_webpage


def process_shortlisted_companies(eligible_companies, webpage_data):

    eligible_domains = {
        item["company"]["domain"].strip().lower()
        for item in eligible_companies
        if item.get("company", {}).get("domain")
    }

    results = []

    # Research only shortlisted companies.
    processed_urls = set()
    for page in webpage_data.get("pages", []):

        domain = (page.get("company_domain") or "").strip().lower()
        page_url = (
            page.get("canonical_url")
            or page.get("source_url")
            or page.get("url")
            or ""
        ).strip()

        if page_url:
            normalized_url = page_url.rstrip("/").lower()

            if normalized_url in processed_urls:
                continue

            processed_urls.add(normalized_url)

        if not domain or domain.strip().lower() not in eligible_domains:
            continue

        print("\nResearching shortlisted company:", domain)

        try:
            result = process_webpage(page)

            results.append({
                "company_domain": domain,
                "status": "success",
                "research_result": result
            })

        except Exception as error:
            print(f"Research failed for {domain}: {error}")

            results.append({
                "company_domain": domain,
                "status": "failed",
                "error": str(error)
            })

    return {
        "companies_researched": len(
            set(item["company_domain"] for item in results)
        ),
        "pages_processed": len(results),
        "results": results
    }
