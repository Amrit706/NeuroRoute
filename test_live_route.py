import unittest
from unittest.mock import patch

from engine import run_query
from provider import EXPERT_MODEL, MODEL, ProviderError


class ModelRoutingTests(unittest.TestCase):
    def test_compound_tool_escalation(self):
        result = run_query("Calculate (2 + 3) * 4", live=False)
        self.assertEqual(result["path"], ["calculator", "expression_tool"])
        self.assertEqual(result["answer"], 20)
        self.assertIsNone(run_query("Calculate (9 + 1) / 0")["answer"])

    def test_summary_escalates_once(self):
        with patch("engine.complete", side_effect=[
            ("Processed 7.", {"model": MODEL, "input_tokens": 12, "output_tokens": 4}),
            ("Processed 9.", {"model": EXPERT_MODEL, "input_tokens": 13, "output_tokens": 5}),
        ]) as call:
            result = run_query("Please condense: Processed 9.")
        self.assertEqual(call.call_count, 2)
        self.assertEqual(result["path"], ["summarize", "expert"])
        self.assertEqual(result["answer"], "Processed 9.")
        self.assertEqual(result["status"], "generated")

    def test_two_failed_checks_stop(self):
        with patch("engine.complete", return_value=("Processed 7.", {})) as call:
            result = run_query("Summarize: Processed 9.")
        self.assertEqual(call.call_count, 2)
        self.assertIsNone(result["answer"])
        self.assertEqual(result["status"], "unresolved")

    def test_offline_never_calls_groq(self):
        with patch("engine.complete") as call:
            self.assertEqual(run_query("Summarize: Hello", live=False)["status"], "unresolved")
            call.assert_not_called()

    def test_service_failure_is_visible(self):
        with patch("engine.complete", side_effect=ProviderError("Groq unavailable")):
            result = run_query("Summarize: Hello")
        self.assertEqual(result["status"], "provider_error")
        self.assertTrue(result["trace"][0]["usage_unknown"])
