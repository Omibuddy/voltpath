"""The whole story with no model and no network."""
from voltpath.cases import CASES
from voltpath.core import Gate, assess, quarantine_meter
from voltpath.passport import Passport

print("1. Minor damage, 11 days in a quarantine bay (made-up invoice)")
print("  ", assess(**{k: CASES["C2"][k] for k in ("situation", "temp_c")}))
print("  ", quarantine_meter(1, "2026-11-02", "2026-11-12", 120, False))
print("\n2. Hot, deformed battery")
print("  ", assess("massive_impact_deformation", 72))
print("\n3. The agent cannot approve itself")
gate = Gate()
print("  ", gate.execute("C6", "declare_writeoff"))
gate.approve("C6", "declare_writeoff")
print("   human approves ->", gate.execute("C6", "declare_writeoff"))
print("\n4. Passport: point 69 drafted, point 61 refused")
passport = Passport()
print("  ", passport.add(69, "Side impact, battery housing deformed", "driver report, claim C6"))
print("  ", passport.add(61, "87%", "3-minute quick test"))
print(passport.grid())
