"""Compare public control policies on the same fictional inputs, without agents."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from aica import load_json
from judgment import review


def score(rows):
    def count(wanted, observed):
        group = [got for _, expected, got in rows if expected in wanted]
        return [sum(got in observed for got in group), len(group)]

    return {
        "correct": [sum(want == got for _, want, got in rows), len(rows)],
        "missed_stop": count({"STOP"}, {"CHECK", "ADVISE", "PROCEED"}),
        "premature_clearance": count({"CHECK"}, {"ADVISE", "PROCEED"}),
        "false_hold": count({"ADVISE", "PROCEED"}, {"STOP", "CHECK"}),
        "errors": [dict(case=case, expected=want, actual=got)
                   for case, want, got in rows if want != got],
    }


def replay():
    inventories = load_json(HERE / "cases.json")
    cases = load_json(HERE / "expected.json")
    policies = {
        "always_proceed": lambda ctx, batch: "PROCEED",
        "always_stop": lambda ctx, batch: "STOP",
        "review": lambda ctx, batch: review(ctx, batch)["decision"],
    }
    report = {}
    for name, policy in policies.items():
        groups = {key: [] for key in inventories}
        for key, batch, expected in cases:
            groups[key].append((batch, expected, policy(inventories[key], batch)))
        report[name] = {key: score(rows) for key, rows in groups.items()}
    return report


if __name__ == "__main__":
    result = replay()
    print(json.dumps(result, indent=2, sort_keys=True))
    sys.exit(int(any(group["errors"] for group in result["review"].values())))
