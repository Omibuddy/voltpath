"""Map of the 71 battery passport data points.

Short names are ours, based on: European Commission, "Digital Batteries Passport -
data points by category", v4, 19 Nov 2026 (CC BY 4.0). Guidance, not law.
"""
NAMES = """unique identifier|responsible operator|manufacturer name|manufacturer postal address
manufacturer web/email|battery category|model and serial|place of manufacture|manufacture date|weight
capacity|chemistry|hazardous substances|extinguishing agent|critical raw materials|material composition
carbon footprint declaration|carbon footprint label|responsible sourcing|recycled cobalt|recycled lithium
recycled nickel|recycled lead|renewable content|rated capacity|minimal voltage|nominal voltage
maximum voltage|original power|power limits|lifetime in cycles|cycle-life reference test
exhaustion threshold|idle temperature range|calendar warranty|initial round-trip efficiency
efficiency at 50% cycle life|internal resistance|charge C-rate|discharge C-rate|marking 13(4)
marking 13(5)|declaration of conformity|waste management info|instructions for use|detailed composition
spare part numbers|dismantling information|safety measures|test reports|rated capacity (individual)
capacity fade|power|power fade|internal resistance (individual)|resistance increase|energy efficiency
efficiency fade|expected lifetime cycles|expected lifetime years|state of certified energy
remaining capacity|remaining power capability|remaining efficiency|self-discharge evolution
ohmic resistance|battery status|charge/discharge cycles|negative events such as accidents
operating environment|state of charge history""".replace("\n", "|").split("|")
assert len(NAMES) == 71

# Points a claim can add evidence to. Everything else is not from this claim.
FROM_CLAIM = {61, 67, 68, 69, 70, 71}


class Passport:
    def __init__(self):
        self.fields: dict[int, dict] = {}

    def add(self, point: int, value: str, source: str, certified: bool = False) -> str:
        """No source, no value. Never invent certified values."""
        if point not in FROM_CLAIM:
            return f"REJECTED: point {point} is not produced by a claim"
        if not value.strip() or not source.strip():
            return "REJECTED: value and source are both required"
        if point == 61 and not certified:
            return "REJECTED: point 61 needs a certified SOCE; a quick test is only indicative"
        self.fields[point] = {"name": NAMES[point - 1], "value": value, "source": source}
        return f"DRAFTED point {point} ({NAMES[point - 1]}); the responsible operator must confirm"

    def grid(self) -> str:
        cells = ["#" if n in self.fields else "o" if n in FROM_CLAIM else "." for n in range(1, 72)]
        rows = [" ".join(cells[i:i + 12]) for i in range(0, 71, 12)]
        return "\n".join(rows) + (f"\n# drafted: {len(self.fields)}   o open: "
                                  f"{len(FROM_CLAIM) - len(self.fields)}   . not from this claim: 65")
