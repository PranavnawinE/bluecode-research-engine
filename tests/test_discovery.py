
import unittest

from discovery.normalizer import normalize_companies


class TestDiscoveryNormalization(unittest.TestCase):

    def setUp(self):
        self.sample_data = {
            "data": [
                {
                    "domain": "techflow.in",
                    "organization": "TechFlow Solutions",
                    "country": "India",
                    "industry": "Software Development",
                    "employees": 120,
                    "emails": 45
                },
                {
                    "domain": "cloudmatrix.in",
                    "organization": "CloudMatrix Technologies",
                    "country": "India",
                    "industry": "Cloud Computing",
                    "employees": 250,
                    "emails": 80
                }
            ]
        }

    def test_company_count(self):
        result = normalize_companies(self.sample_data)
        self.assertEqual(len(result), 2)

    def test_email_count(self):
        result = normalize_companies(self.sample_data)
        self.assertEqual(result[0]["email_count"], 45)

    def test_domain_normalization(self):
        result = normalize_companies(self.sample_data)
        self.assertEqual(result[0]["domain"], "techflow.in")

    def test_duplicate_removal(self):
        duplicate_data = {
            "data": [
                self.sample_data["data"][0],
                self.sample_data["data"][0]
            ]
        }

        result = normalize_companies(duplicate_data)
        self.assertEqual(len(result), 1)

    def test_missing_domain(self):
        invalid_data = {
            "data": [
                {"organization": "Unknown Company"}
            ]
        }

        result = normalize_companies(invalid_data)
        self.assertEqual(len(result), 0)


if __name__ == "__main__":
    unittest.main()
