import unittest

from engine import run_query


class EngineTests(unittest.TestCase):
    def test_query_paths(self):
        boarding = "Boarding closes 18 minutes before departure."
        cases = [
            ("Uppercase: hello Amrit",
             ["direct"], "accepted", "HELLO AMRIT", None),
            ("Calculate 7 - 7",
             ["calculator"], "accepted", 0, None),
            ("According to the handbook, when does boarding close?",
             ["retrieval"], "accepted", boarding, "OPS-01"),
            ("When does boarding close?",
             ["direct", "retrieval"], "accepted", boarding, "OPS-01"),
            ("When does the airport cafe open?",
             ["direct", "retrieval"], "unresolved", None, None),
            ("Calculate 9 / 0",
             ["calculator"], "unresolved", None, None),
            ("What time does boarding close?",
             ["direct", "retrieval"], "accepted", boarding, "OPS-01"),
            ("Handbook: cabin baggage allowance per passenger?",
             ["retrieval"], "accepted",
             "The cabin baggage allowance is 8 kg per passenger.", "OPS-02"),
            ("When does boarding open?",
             ["direct", "retrieval"], "unresolved", None, None),
        ]

        for prompt, path, status, answer, source in cases:
            with self.subTest(prompt=prompt):
                result = run_query(prompt)
                self.assertEqual(result["path"], path)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["answer"], answer)
                self.assertEqual(result["source"], source)

    def test_execution_trace(self):
        cases = [
            ("Uppercase: hello Amrit", ["accepted"]),
            ("What time does boarding close?", ["escalated", "accepted"]),
            ("When does boarding open?", ["escalated", "unresolved"]),
            ("Calculate 7 - 7", ["accepted"]),
        ]

        for prompt, expected_outcomes in cases:
            with self.subTest(prompt=prompt):
                result = run_query(prompt)
                trace = result["trace"]

                self.assertEqual([s["outcome"] for s in trace], expected_outcomes)
                self.assertEqual([s["route"] for s in trace], result["path"])
                self.assertEqual(trace[-1]["outcome"], result["status"])

                for step in trace:
                    self.assertTrue(step["reason"].strip())
                    self.assertGreaterEqual(step["latency_ms"], 0)