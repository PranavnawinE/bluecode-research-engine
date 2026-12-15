
def normalize_companies(hunter_data):
    companies = []
    seen_domains = set()

    for item in hunter_data.get("data", []):
        domain = item.get("domain")

        if not domain:
            continue

        domain = domain.lower().strip()

        # Avoid duplicate companies
        if domain in seen_domains:
            continue

        seen_domains.add(domain)

        company = {
            "name": item.get("organization"),
            "domain": domain,
            "country": item.get("country"),
            "industry": item.get("industry"),
            "employee_count": item.get("employees"),
            "email_count": item.get("emails", 0)
        }

        companies.append(company)

    return companies
