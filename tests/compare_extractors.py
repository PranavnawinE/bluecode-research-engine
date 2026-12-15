
import json

from models.signal_classifier import classify_text
from research.extractor import extract_signals


with open("data/mock_webpages.json", "r", encoding="utf-8") as file:
    webpage_data = json.load(file)


for page in webpage_data["pages"]:

    domain = page["company_domain"]
    content = page["content"]

    print("\n" + "=" * 65)
    print("COMPANY:", domain)
    print("PAGE:", page["title"])
    print("=" * 65)

    # Run keyword extractor on this page only
    keyword_results = extract_signals({"pages": [page]})

    print("\nKEYWORD EXTRACTOR:")

    if keyword_results:
        for item in keyword_results:
            print(item["signal_type"])
    else:
        print("No signals detected")

    # Run Hugging Face classifier
    hf_results = classify_text(content)

    print("\nHUGGING FACE MODEL:")

    for item in hf_results:
        print(
            item["signal_type"],
            ":",
            item["score"]
        )
