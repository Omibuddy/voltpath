"""Deterministic rules. The model explains; this code decides.

Matrix: VDA "Handlungsempfehlung zum Bergen, Abschleppen und Transportieren von
verunfallten Elektrofahrzeugen", v1.0 (Dec 2025), pages 20-21, paraphrased.
The guideline is non-binding and manufacturer instructions override it.
"""
from datetime import date, timedelta

# situation -> (risk, hint number, max monitoring when justified and documented)
MATRIX = {
    "breakdown_no_hv": ("low", 1, None),
    "minor_damage_no_hv": ("low", 1, None),
    "accident_airbag_hv_unclear": ("low", 2, "24 hours"),
    "flooded_stationary": ("moderate", 3, "3 working days"),
    "fire_warning_or_after_fire": ("raised", 4, "3 working days"),
    "swept_away_or_opened": ("raised", 4, "3 working days"),
    "massive_impact_deformation": ("raised", 5, "3 working days"),
}


def assess(situation: str, temp_c: float | None) -> dict:
    """Apply the matrix. Anything it does not cover goes to a human."""
    if situation not in MATRIX:
        return {"needs_human": True, "reason": "unknown situation"}
    risk, hint, window = MATRIX[situation]
    result = {"situation": situation, "risk": risk, "hint": hint,
              "max_quarantine_if_justified": window,
              "hv_workshop_promptly": hint in (2, 3, 4),
              "call_fire_brigade": False, "needs_human": False, "reason": ""}
    if temp_c is None:
        result.update(needs_human=True, reason="no battery temperature")
    elif temp_c > 70:
        result.update(call_fire_brigade=True, needs_human=True, reason="above 70 C")
    elif hint <= 3 and temp_c > 60:
        result.update(needs_human=True, reason="above the 60 C this row assumes")
    elif hint == 5 and temp_c < 65:
        result.update(max_quarantine_if_justified=None,
                      reason="below 65 C: further quarantine generally not justified")
    return result


def _working_days_end(start: date, days: int) -> date:
    current = start
    while days:
        current += timedelta(days=1)
        if current.weekday() < 5:  # public holidays are ignored
            days -= 1
    return current


def quarantine_meter(hint: int, start: str, end: str, daily_eur: float,
                     documented_reason: bool) -> dict:
    """Which billed days are not covered by a quarantine recommendation?"""
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    billed = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    covered_until = None
    if documented_reason and hint == 2:
        covered_until = first
    elif documented_reason and hint >= 3:
        covered_until = _working_days_end(first, 3)
    uncovered = [d for d in billed if covered_until is None or d > covered_until]
    return {"days_billed": len(billed), "days_needing_justification": len(uncovered),
            "eur_needing_justification": round(len(uncovered) * daily_eur, 2),
            "note": "Storage can have other valid reasons; this is a flag, not a verdict."}


NEEDS_APPROVAL = {"extend_quarantine", "declare_writeoff"}
COST_LIMIT_EUR = 1000


class Gate:
    """Server-side approval: the agent cannot approve its own actions."""

    def __init__(self):
        self.approved: set[tuple] = set()
        self.log: list[str] = []

    def approve(self, claim_id: str, action: str):
        """Called by the human-facing code only, never exposed as a tool."""
        self.approved.add((claim_id, action))

    def execute(self, claim_id: str, action: str, cost_eur: float = 0) -> str:
        risky = action in NEEDS_APPROVAL or cost_eur > COST_LIMIT_EUR
        if risky and (claim_id, action) not in self.approved:
            outcome = f"BLOCKED: {action} on {claim_id} needs human approval"
        else:
            self.approved.discard((claim_id, action))
            outcome = f"DONE (mock): {action} on {claim_id}, EUR {cost_eur:.0f}"
        self.log.append(outcome)
        return outcome
