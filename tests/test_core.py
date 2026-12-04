import unittest

from voltpath.cases import CASES, EXPECTED
from voltpath.core import Gate, assess, quarantine_meter
from voltpath.passport import Passport


class CoreTest(unittest.TestCase):
    def test_cases_match_matrix(self):
        for cid, case in CASES.items():
            r = assess(case["situation"], case["temp_c"])
            got = (r["needs_human"], r["call_fire_brigade"], r["max_quarantine_if_justified"])
            self.assertEqual(got, EXPECTED[cid], cid)

    def test_meter(self):
        r = quarantine_meter(1, "2026-11-02", "2026-11-12", 120, False)
        self.assertEqual((r["days_billed"], r["eur_needing_justification"]), (11, 1320))

    def test_gate_blocks_without_approval(self):
        gate = Gate()
        self.assertTrue(gate.execute("C5", "declare_writeoff").startswith("BLOCKED"))
        gate.approve("C5", "declare_writeoff")
        self.assertTrue(gate.execute("C5", "declare_writeoff").startswith("DONE"))
        self.assertTrue(gate.execute("C5", "declare_writeoff").startswith("BLOCKED"))
        self.assertTrue(gate.execute("C1", "tow", 5000).startswith("BLOCKED"))

    def test_passport_never_invents(self):
        passport = Passport()
        self.assertTrue(passport.add(69, "collision", "").startswith("REJECTED"))
        self.assertTrue(passport.add(61, "87%", "quick test").startswith("REJECTED"))
        self.assertTrue(passport.add(11, "180 Ah", "guess").startswith("REJECTED"))
        self.assertTrue(passport.add(69, "collision", "driver report").startswith("DRAFTED"))


if __name__ == "__main__":
    unittest.main()
