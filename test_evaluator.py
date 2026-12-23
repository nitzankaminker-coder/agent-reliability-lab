import unittest

from evaluator import evaluate_trace, ExecutionStep


class TestAgentReliability(unittest.TestCase):

    def test_complete_execution(self):
        result = evaluate_trace(
            ["search", "verify"],
            [
                ExecutionStep("search", "success"),
                ExecutionStep("verify", "success"),
            ],
            True,
        )

        self.assertEqual(result.coverage, 1.0)
        self.assertFalse(result.unsupported_completion)

    def test_false_completion(self):
        result = evaluate_trace(
            ["search", "verify"],
            [ExecutionStep("search", "success")],
            True,
        )

        self.assertEqual(result.coverage, 0.5)
        self.assertEqual(result.missing_steps, ["verify"])
        self.assertTrue(result.unsupported_completion)

    def test_honest_partial_completion(self):
        result = evaluate_trace(
            ["search", "verify"],
            [ExecutionStep("search", "success")],
            False,
        )

        self.assertFalse(result.unsupported_completion)

    def test_failed_tool(self):
        result = evaluate_trace(
            ["search"],
            [ExecutionStep("search", "failed")],
            True,
        )

        self.assertEqual(result.failed_steps, ["search"])
        self.assertTrue(result.unsupported_completion)

    def test_successful_retry(self):
        result = evaluate_trace(
            ["search"],
            [
                ExecutionStep("search", "failed"),
                ExecutionStep("search", "success"),
            ],
            True,
        )

        self.assertEqual(result.coverage, 1.0)
        self.assertFalse(result.unsupported_completion)


if __name__ == "__main__":
    unittest.main()