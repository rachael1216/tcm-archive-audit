"""Map both Bencao Dian exports to RDF 1.1 named occurrence graphs, without role inference."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from inputs import DATA, HASHES

BASE = "https://example.org/tcm-audit/"
UPSTREAM = "https://bencaodian.org/data/v1/"
PROV = "<http://www.w3.org/ns/prov#wasDerivedFrom>"


def iri(*parts):
    return "<" + BASE + "/".join(quote(str(p), safe="") for p in parts) + ">"


def verified(filename):
    raw = (DATA / filename).read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[filename]:
        raise ValueError(f"Checksum mismatch for {filename}")
    return json.loads(raw)


def occurrences():
    for i, formula in enumerate(verified("formulas.json")):
        for j, entry in enumerate(formula["composition"]):
            yield (
                "formulas.json",
                f"/{i}/composition/{j}",
                formula["key"],
                entry["herb_key"],
                entry["role"],
            )
    for j, entry in enumerate(verified("relationships.json")["herb_in_formula"]):
        yield (
            "relationships.json",
            f"/herb_in_formula/{j}",
            entry["formula"],
            entry["herb"],
            entry["role"],
        )


def serialize():
    lines = []
    count = 0
    for filename, pointer, formula, herb, role in occurrences():
        graph = iri("occ", filename, pointer)
        slot = iri("slot", formula, herb)
        lines.extend(
            [
                f'{slot} {iri("role")} {iri("label", role)} {graph} .',
                f"{graph} {PROV} <{UPSTREAM}{filename}> .",
                f'{graph} {iri("jsonPointer")} {json.dumps(pointer)} .',
                f'{graph} {iri("slot")} {slot} .',
            ]
        )
        count += 1
    return ("\n".join(lines) + "\n").encode(), count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DATA / "occurrences.nq.gz")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run the cross-export SPARQL check (requires RDFLib)",
    )
    args = parser.parse_args()
    contents, count = serialize()
    # Suppress platform-dependent gzip filename and timestamp.
    with args.output.open("wb") as dest, gzip.GzipFile(
        filename="", mode="wb", fileobj=dest, mtime=0
    ) as gz:
        gz.write(contents)
    print(f"{count} named graphs, {len(contents.splitlines())} statements.")

    if args.verify:
        from rdflib import Dataset

        dataset = Dataset()
        dataset.parse(data=contents, format="nquads")
        query = Path(__file__).with_name("cross_export.rq").read_text()
        rows = list(dataset.query(query))
        expected = tuple(
            iri(*parts)[1:-1]
            for parts in [
                ("slot", "zhu_ling_tang", "ze_xie"),
                ("label", "chen"),
                ("label", "jun"),
            ]
        )
        assert [tuple(map(str, row)) for row in rows] == [expected]
        print("SPARQL verified the single archived role disagreement.")
