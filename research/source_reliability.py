
from urllib.parse import urlparse


SOURCE_SCORES = {
    "official": 1.00,
    "government": 1.00,
    "news": 0.85,
    "job_portal": 0.80,
    "industry_blog": 0.60,
    "unknown": 0.40
}


GOVERNMENT_DOMAINS = (
    ".gov",
    ".gov.in",
    ".nic.in"
)

NEWS_DOMAINS = (
    "reuters.com",
    "bbc.com",
    "techcrunch.com",
    "economictimes.indiatimes.com"
)

JOB_PORTALS = (
    "linkedin.com",
    "indeed.com",
    "naukri.com"
)


def classify_source(source_url, company_domain=None):

    if not source_url:
        return {
            "source_category": "unknown",
            "reliability_score": SOURCE_SCORES["unknown"]
        }

    hostname = urlparse(source_url).hostname

    if not hostname:
        return {
            "source_category": "unknown",
            "reliability_score": SOURCE_SCORES["unknown"]
        }

    hostname = hostname.lower().removeprefix("www.")

    # Official company website
    if company_domain:
        company_domain = company_domain.lower().removeprefix("www.")

        if hostname == company_domain or hostname.endswith("." + company_domain):
            category = "official"
        else:
            category = None
    else:
        category = None

    # Government websites
    if category is None and any(
        hostname.endswith(domain)
        for domain in GOVERNMENT_DOMAINS
    ):
        category = "government"

    # Established news publications
    if category is None and any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in NEWS_DOMAINS
    ):
        category = "news"

    # Job portals
    if category is None and any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in JOB_PORTALS
    ):
        category = "job_portal"

    # Other websites
    if category is None:
        category = "industry_blog"

    return {
        "source_category": category,
        "reliability_score": SOURCE_SCORES[category]
    }
