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
        ]

        for prompt, path, status, answer, source in cases:
            with self.subTest(prompt=prompt):
                result = run_query(prompt)
                self.assertEqual(result["path"], path)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["answer"], answer)
                self.assertEqual(result["source"], source)