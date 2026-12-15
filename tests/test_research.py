
import unittest

from research.extractor import extract_signals


class TestResearchExtraction(unittest.TestCase):

    def test_sales_hiring_detection(self):
        data = {
            "pages": [{
                "company_domain": "test.example",
                "url": "https://example.com/careers",
                "published_date": "2026-11-20",
                "content": "We are hiring five sales executives."
            }]
        }

        results = extract_signals(data)

        self.assertIn(
            "sales_hiring",
            [item["signal_type"] for item in results]
        )

    def test_funding_detection(self):
        data = {
            "pages": [{
                "company_domain": "test.example",
                "url": "https://example.com/news",
                "published_date": "2026-11-20",
                "content": "We raised Series A funding."
            }]
        }

        results = extract_signals(data)

        self.assertIn(
            "funding",
            [item["signal_type"] for item in results]
        )

    def test_no_signal(self):
        data = {
            "pages": [{
                "company_domain": "test.example",
                "url": "https://example.com/about",
                "published_date": "2026-11-20",
                "content": "We provide software services."
            }]
        }

        results = extract_signals(data)

        self.assertEqual(len(results), 0)


if __name__ == "__main__":
    unittest.main()
