

import json

from discovery.normalizer import normalize_companies
from research.extractor import extract_signals


# Read mock Hunter response
with open("data/mock_hunter_response.json", "r") as file:
    hunter_data = json.load(file)

companies = normalize_companies(hunter_data)

# Read synthetic webpage data
with open("data/mock_webpages.json", "r") as file:
    webpage_data = json.load(file)

# Extract buying signals
signals = extract_signals(webpage_data)

print("\nDISCOVERED COMPANIES:", len(companies))
print("EXTRACTED SIGNALS:", len(signals))

for signal in signals:
    print("\nCompany:", signal["company_domain"])
    print("Signal:", signal["signal_type"])
    print("Keywords:", signal["matched_keywords"])
    print("Source:", signal["source_url"])
