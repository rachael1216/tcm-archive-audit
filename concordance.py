"""Select attested roles under nested editorial policies. The loss unit is always a text."""

from collections import Counter, defaultdict
from itertools import combinations, product
from functools import lru_cache
from pathlib import Path
import argparse, json
from export_rdf import verified

ROOT = Path(__file__).resolve().parent
FORM = verified("formulas.json")
POLICIES = ("text", "chapter", "formula", "row")
books = sorted(set(f["source_text_key"] for f in FORM))
roles = {f["key"]: {r["herb_key"]: r["role"] for r in f["composition"]} for f in FORM}
assert len(roles) == 112 and sum(map(len, roles.values())) == 751
rows = [
    (
        f["source_text_key"],
        f.get("source_chapter") or None,
        f["key"],
        r["herb_key"],
        r["role"],
        i,
        j,
    )
    for i, f in enumerate(FORM)
    for j, r in enumerate(f["composition"])
]
idx = defaultdict(list)
for r in rows:
    idx[r[3]].append(r)


def project(d, policy):
    """Return all admissible matches per book and whether it must be excerpted."""
    parts = defaultdict(list)
    for h in d:
        for r in idx[h]:
            b, c, f, h0, v, i, j = r
            key = dict(text=b, chapter=c, formula=f, row=(i, j), imputed=c or f)[policy]
            parts[b, key].append((h0, v, i, j))
    bad = set()
    safe = defaultdict(set)
    for (b, key), rr in parts.items():
        if any(d[h] != v for h, v, i, j in rr):
            bad.add(b)
        else:
            safe[b].update(h for h, v, i, j in rr)
    return [(b, frozenset(hs), int(b in bad)) for b, hs in sorted(safe.items()) if hs]


def plan(d, policy, t, groups=None):
    if groups is None:
        groups = project(d, policy)
    need = tuple(max(0, t + 1 - sum(h in s and not c for b, s, c in groups)) for h in d)
    paid = [(b, s) for b, s, c in groups if c]
    if any(req > sum(h in s for b, s in paid) for h, req in zip(d, need)):
        return None
    zero = (0,) * len(d)
    dp = {need: ()}
    for b, s in paid:
        for u, sel in tuple(dp.items()):
            v = tuple(max(0, q - int(h in s)) for h, q in zip(d, u))
            if v not in dp or len(sel) + 1 < len(dp[v]):
                dp[v] = sel + (b,)
    return dp[zero]


def keep(d, policy, selected):
    """Return the actual JSON coordinates retained, including off-query rows."""

    def unit(r):
        b, c, f, h, v, i, j = r
        return b, dict(text=b, chapter=c, formula=f, row=(i, j))[policy]

    banned = {unit(r) for r in rows if r[3] in d and r[4] != d[r[3]]}
    dirty = {b for b, x in banned}
    return [
        r for r in rows if r[0] not in dirty or (r[0] in selected and unit(r) not in banned)
    ]


def oracle(d, policy, t):
    """Independent binary occurrence formulation. Variables are editorial units,
    the indicator of using each text for an herb, and the partial-text indicators."""
    import numpy as np
    from scipy.optimize import milp, Bounds, LinearConstraint
    from scipy.sparse import coo_matrix

    cell = {}
    bybook = defaultdict(set)
    match = defaultdict(set)
    blocked = set()
    for b, c, f, h, v, i, j in rows:
        if h not in d:
            continue
        atom = (b, dict(text=b, chapter=c, formula=f, row=(i, j))[policy])
        k = cell.setdefault(atom, len(cell))
        bybook[b].add(k)
        if d[h] != v:
            blocked.add(k)
        else:
            match[b, h].add(k)
    n = len(cell)
    used = {k: n + j for j, k in enumerate(match)}
    cut = {b: n + len(used) + j for j, b in enumerate(bybook)}
    size = n + len(used) + len(cut)
    obj = np.zeros(size)
    upper = np.ones(size)
    for j in blocked:
        upper[j] = 0
    I = []
    J = []
    V = []
    lb = []

    def add(pairs, rhs):
        for j, a in pairs:
            I.append(len(lb))
            J.append(j)
            V.append(a)
        lb.append(rhs)

    for b, j in cut.items():
        obj[j] = 1
        if bybook[b] & blocked:
            for k in bybook[b]:
                add([(j, 1), (k, -1)], 0)
    for k, j in used.items():
        add([(j, -1)] + [(a, 1) for a in match[k]], 0)
    for h in d:
        add([(j, 1) for (b, x), j in used.items() if x == h], t + 1)
    m = coo_matrix((V, (I, J)), shape=(len(lb), size)).tocsc()
    r = milp(
        obj,
        integrality=np.ones(size),
        bounds=Bounds(np.zeros(size), upper),
        constraints=LinearConstraint(m, lb, np.inf),
    )
    if r.status == 2:
        return None
    assert r.success, r.message
    return round(r.fun)


def solve(key, policy, t):
    d = roles[key]
    selected = plan(d, policy, t)
    if selected is None:
        return None
    view = keep(d, policy, set(selected))
    assert all(d[h] == v for b, c, f, h, v, i, j in view if h in d)
    coverage = {h: sorted({r[0] for r in view if r[3] == h}) for h in d}
    assert all(len(x) > t for x in coverage.values())
    k = Counter(r[0] for r in view)
    full = Counter(r[0] for r in rows)
    assert sorted(b for b in k if k[b] != full[b]) == list(selected)
    return dict(
        cost=len(selected),
        excerpts=selected,
        coverage=coverage,
        pointers=[f"/{i}/composition/{j}" for b, c, f, h, v, i, j in view if h in d],
    )


def cost(sel):
    return None if sel is None else len(sel)


def run(out):
    plans = {}
    report = {}
    checks = 0
    replays = 0
    for p in POLICIES:
        report[p] = {}
        for t in range(4):
            counts = Counter()
            for key, d in roles.items():
                sol = solve(key, p, t)
                val = sol["cost"] if sol else None
                assert oracle(d, p, t) == val, (key, p, t)
                checks += 1
                counts[str(val) if val != None else "lost"] += 1
                if sol:
                    for lost in combinations(books, t):
                        assert all(set(s).difference(lost) for s in sol["coverage"].values())
                        replays += 1
                plans[f"{key}/{p}/{t}"] = sol
            report[p][t] = dict(sorted(counts.items()))

    def summarize(items, levels):
        ans = {}
        for p in levels:
            projected = [(d, project(d, p)) for d in items]
            ans[p] = [
                dict(Counter(str(cost(plan(d, p, t, g))) for d, g in projected))
                for t in (0, 1)
            ]
        return ans

    triples = sorted({z for d in roles.values() for z in combinations(sorted(d.items()), 3)})
    herbs = sorted(h for h, v in idx.items() if len({r[4] for r in v}) == 4)
    assert len(herbs) == 3
    grid = [dict(zip(herbs, v)) for v in product(("jun", "chen", "zuo", "shi"), repeat=3)]
    score = {p: [[cost(plan(d, p, t)) for d in grid] for t in (0, 1)] for p in POLICIES}
    critical = {}
    for key, d in roles.items():
        g = project(d, "row")
        weak = min(sum(h in s for b, s, c in g) for h in d)
        critical[key] = [h for h in d if sum(h in s for b, s, c in g) == weak]
    stats = dict(
        full=report,
        chapters=len({(r[0], r[1]) for r in rows}),
        missing_chapter=sum(not f.get("source_chapter") for f in FORM),
        alt_chapter=summarize(list(roles.values()), ["imputed"]),
        herbs=herbs,
        grid=score,
        triples=len(triples),
        observed=summarize(list(map(dict, triples)), POLICIES),
        critical=critical,
        checks=checks,
        replays=replays,
    )
    for name, data in (("plans", plans), ("audit", stats)):
        (out / (name + ".json")).write_text(json.dumps(data, sort_keys=True, indent=1) + "\n")
    print(
        json.dumps(
            {k: v for k, v in stats.items() if k not in ("grid", "critical")}, indent=None
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "results")
    ap.add_argument("--formula", choices=roles)
    ap.add_argument("--policy", default="formula", choices=POLICIES)
    ap.add_argument("--loss", type=int, choices=range(4), default=1)
    a = ap.parse_args()
    if a.formula:
        print(json.dumps(solve(a.formula, a.policy, a.loss), indent=2))
    else:
        a.out.mkdir(parents=True, exist_ok=True)
        run(a.out)
