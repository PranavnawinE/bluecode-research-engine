def calculate_company_fit(company, icp):

    criteria = icp.get("criteria", {})

    score = 0
    max_score = 0
    matched_criteria = []
    missing_criteria = []

    # 1. Industry matching (45 points)
    target_industries = [
        item.lower()
        for item in criteria.get("industry", [])
    ]

    company_industry = (
        company.get("industry") or ""
    ).lower()

    if target_industries:
        max_score += 45

        if company_industry and any(
            industry in company_industry
            or company_industry in industry
            for industry in target_industries
        ):
            score += 45
            matched_criteria.append("industry")
        else:
            missing_criteria.append("industry")

    # 2. Geography matching (30 points)
    target_countries = [
        item.lower()
        for item in criteria.get("country", [])
    ]

    company_country = (
        company.get("country") or ""
    ).lower()

    if target_countries:
        max_score += 30

        if company_country in target_countries:
            score += 30
            matched_criteria.append("country")
        else:
            missing_criteria.append("country")

    # 3. Employee range matching (25 points)
    min_employees = criteria.get("employee_min")
    max_employees = criteria.get("employee_max")
    employee_count = company.get("employee_count")

    if min_employees is not None or max_employees is not None:
        max_score += 25

        if employee_count is None:
            missing_criteria.append("employee_count")

        elif (
            (min_employees is None or employee_count >= min_employees)
            and
            (max_employees is None or employee_count <= max_employees)
        ):
            score += 25
            matched_criteria.append("employee_count")

        else:
            missing_criteria.append("employee_count")

    # 4. Normalize score when information is missing.
    fit_score = (
        round((score / max_score) * 100, 2)
        if max_score > 0
        else 0
    )

    return {
        "fit_score": fit_score,
        "matched_criteria": matched_criteria,
        "missing_criteria": missing_criteria,
        "known_criteria_score": score,
        "maximum_known_score": max_score
    }


def filter_companies(companies, icp, minimum_score=60):

    shortlisted = []
    rejected = []

    for company in companies:

        result = calculate_company_fit(company, icp)

        record = {
            "company": company,
            "fit": result
        }

        if result["fit_score"] >= minimum_score:
            shortlisted.append(record)
        else:
            rejected.append(record)

    shortlisted.sort(
        key=lambda item: item["fit"]["fit_score"],
        reverse=True
    )

    return {
        "shortlisted": shortlisted,
        "rejected": rejected,
        "total_companies": len(companies),
        "shortlisted_count": len(shortlisted),
        "rejected_count": len(rejected)
    }