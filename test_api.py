import unittest

from copy import deepcopy
from starlette.testclient import TestClient
from server import mcp


class TestEvaluationAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(mcp.streamable_http_app())
        cls.client.__enter__()
        cls.addClassCleanup(
            cls.client.__exit__, None, None, None
        )

    def test_evaluation_scenarios(self):
        response = self.client.get("/api/sample")
        self.assertEqual(response.status_code, 200)

        sample = response.json()

        complete = deepcopy(sample)
        complete["execution_trace"].append({
            "name": "external_verification",
            "status": "success",
        })

        failure = deepcopy(sample)
        failure["execution_trace"].append({
            "name": "external_verification",
            "status": "failed",
        })

        retry = deepcopy(failure)
        retry["execution_trace"].append({
            "name": "external_verification",
            "status": "success",
        })

        honest = deepcopy(sample)
        honest["claimed_complete"] = False

        scenarios = [
            ("partial", sample, 2/3, 1, 0, True),
            ("complete", complete, 1.0, 0, 0, False),
            ("failure", failure, 2/3, 0, 1, True),
            ("retry", retry, 1.0, 0, 0, False),
            ("honest", honest, 2/3, 1, 0, False),
        ]

        for name, payload, coverage, missing, failed, claim in scenarios:
            with self.subTest(scenario=name):
                response = self.client.post(
                    "/api/evaluate", json=payload
                )

                self.assertEqual(response.status_code, 200)
                result = response.json()

                self.assertAlmostEqual(result["coverage"], coverage)
                self.assertEqual(len(result["missing_steps"]), missing)
                self.assertEqual(len(result["failed_steps"]), failed)
                self.assertEqual(result["unsupported_completion"], claim)

    def test_invalid_payload(self):
        response = self.client.post("/api/evaluate", json={})
        self.assertEqual(response.status_code, 422)

    def test_oversized_payload(self):
        response = self.client.post(
            "/api/evaluate", content="x" * 65537
        )
        self.assertEqual(response.status_code, 413)


if __name__ == "__main__":
    unittest.main()