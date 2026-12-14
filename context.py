"""Compare a concordance with a query that requires all target roles in a single formula."""

from itertools import combinations
from collections import Counter
import json
from concordance import FORM, roles, rows, books, ROOT


def together(d):
    return len({f["source_text_key"] for f in FORM if d <= roles[f["key"]].items()})


def run():
    full = [set(d.items()) for d in roles.values()]
    trip = [set(t) for t in sorted({x for d in full for x in combinations(sorted(d), 3)})]
    totals = {}
    by_text = {b: {(r[3], r[4]) for r in rows if r[0] == b} for b in books}
    assert len({frozenset(d) for d in full}) == 112
    for name, items in [("full", full), ("triple", trip)]:
        # Each request is a set of requested (ingredient, role) pairs.
        freq = Counter(together(d) for d in items)
        totals[name + "_book"] = dict(
            sorted(Counter(sum(d <= v for v in by_text.values()) for d in items).items())
        )
        if name == "full":
            totals[name + "_examples"] = {
                k: [z for z, v in roles.items() if set(d.items()) <= v.items()]
                for k, d in roles.items()
                if together(set(d.items())) > 1
            }
        totals[name] = dict(sorted(freq.items()))

    totals["concentration"] = [
        (b, sum(r[0] == b for r in rows), sum(f["source_text_key"] == b for f in FORM))
        for b in books
    ]
    totals["distinct_roles"] = dict(
        Counter(len({r[4] for r in rows if r[3] == h}) for h in set(r[3] for r in rows))
    )
    # Loss of a particular text, with all admissible excerpts kept.
    from concordance import POLICIES, project

    totals["loss"] = {}
    for policy in POLICIES:
        sets = [(set(d), project(d, policy)) for d in roles.values()]
        totals["loss"][policy] = {
            b: sum(all(any(k != b and h in s for k, s, c in g) for h in d) for d, g in sets)
            for b in books
        }
    print(totals["full"], totals["triple"])
    (ROOT / "results/context.json").write_text(
        json.dumps(totals, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    run()
