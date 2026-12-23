import unittest

from server import audit_sample_execution


class TestSampleAudit(unittest.TestCase):

    def test_sample_coverage(self):
        result = audit_sample_execution()
        self.assertAlmostEqual(result["coverage"], 2 / 3)

    def test_sample_execution_evidence(self):
        result = audit_sample_execution()

        self.assertCountEqual(
            result["completed_steps"],
            ["database_search", "document_search"],
        )

        self.assertEqual(
            result["missing_steps"],
            ["external_verification"],
        )

        self.assertEqual(result["failed_steps"], [])
        self.assertTrue(result["unsupported_completion"])


if __name__ == "__main__":
    unittest.main()