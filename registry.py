"""Count requested names after blinding the labels to within-ID equality patterns."""

from pathlib import Path
from collections import Counter
from itertools import combinations, product
from functools import lru_cache
import argparse, html, json
import hk_audit

ROOT = Path(__file__).parent
DATA = ROOT / "data/hk-pcm/patterns.json"


def extract(raw):
    hk_audit.DATA = raw
    hist, sizes = hk_audit.snapshots()
    assert all(not d["missing_holder"] for d in sizes)
    print(len(hist), sizes)

    def alph(s):
        return "".join(x for x in html.unescape(s) if x.isalnum())

    out = {}
    for label, fn in [("base", str), ("decoded", html.unescape), ("letters_digits", alph)]:
        vals = []
        for seq in hist.values():
            codes = {}
            line = "".join(
                str(codes.setdefault(fn(seq[date]), len(codes))) if date in seq else "-"
                for date in hk_audit.STAMP_HASH
            )
            vals.append(line)
        out[label] = dict(sorted(Counter(vals).items()))
    return out


@lru_cache(None)
def counts(a, b):
    result = Counter()
    for x, y in product(sorted(set(a) - {"-"}), sorted(set(b) - {"-"})):
        # A date can be dropped, taken whole, or stripped of its contrary labels.
        dates = [
            (s == x, r == y, s not in ("-", x) or r not in ("-", y)) for s, r in zip(a, b)
        ]
        for t in (0, 1):
            best = 5
            for k in range(16):
                use = [d for i, d in enumerate(dates) if (k >> i) & 1]
                if all(sum(d[h] for d in use) > t for h in (0, 1)):
                    best = min(best, sum(d[2] for d in use))
            result[f"t{t}_{best if best<5 else 'lost'}"] += 1
    return result


def solve(hist):
    varying = [s for s, n in hist.items() if "1" in s for i in range(n)]
    c = Counter()
    for a, b in combinations(varying, 2):
        c.update(counts(a, b))
    total = sum(v for k, v in c.items() if k.startswith("t0"))
    return dict(sorted(c.items()), ids=len(varying), requests=total)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--raw", type=Path, help="Directory with the four gzipped XML originals")
    p.add_argument("--generate", action="store_true")
    args = p.parse_args()
    if args.raw:
        rebuilt = extract(args.raw)
        if args.generate:
            DATA.write_text(json.dumps(rebuilt, indent=2) + "\n")
        assert json.loads(DATA.read_text()) == rebuilt
    d = {k: solve(v) for k, v in json.loads(DATA.read_text()).items()}
    print(d)
    (ROOT / "results/registry.json").write_text(json.dumps(d, indent=2) + "\n")
