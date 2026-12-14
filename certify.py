"""Read every source pointer through RDFLib, then replay the plan against the resulting triples."""

from pathlib import Path
import json, gzip
from rdflib import Dataset
from rdflib.plugins.sparql import prepareQuery
from concordance import rows, roles, books, ROOT, keep
from export_rdf import iri
from inputs import DATA


def main():
    ds = Dataset(default_union=False)
    ds.parse(data=gzip.decompress((DATA / "occurrences.nq.gz").read_bytes()), format="nquads")
    triple = {
        str(p): (str(s), str(v))
        for s, v, p in ds.query(prepareQuery((ROOT / "roles.rq").read_text()))
    }
    lookup = {f"/{i}/composition/{j}": (b, f, h, v) for b, c, f, h, v, i, j in rows}
    assert len(lookup) == len(triple) == 751
    for p, (b, f, h, v) in lookup.items():
        assert triple[p] == (iri("slot", f, h)[1:-1], iri("label", v)[1:-1])
    n = 0
    for name, sel in json.loads((ROOT / "results/plans.json").read_text()).items():
        if not sel:
            continue
        f, policy, t = name.split("/")
        d = roles[f]
        actual = keep(d, policy, set(sel["excerpts"]))
        assert sel["pointers"] == [
            f"/{i}/composition/{j}" for b, c, k, h, v, i, j in actual if h in d
        ]
        cov = {h: set() for h in d}
        for p in sel["pointers"]:
            b, k, h, v = lookup[p]
            assert triple[p][1] == iri("label", d[h])[1:-1]
            cov[h].add(b)
        assert all(len(v) > int(t) for v in cov.values())
        n += 1
    print("SPARQL retrieved 751 pointers and verified", n, "feasible certificates.")


if __name__ == "__main__":
    main()
