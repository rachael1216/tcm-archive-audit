"""Validate the RDF dataset and SPARQL results for every historical case profile."""

from itertools import combinations
from pathlib import Path

from rdflib import Dataset, Namespace, __version__


def main():
    case_dir = Path(__file__).resolve().parent
    namespace = Namespace("https://example.org/signed-lineage/case#")
    dataset = Dataset()
    dataset.parse(case_dir / "case.trig", format="trig")
    query = (case_dir / "case.rq").read_text(encoding="utf-8")
    full_document_filter = "FILTER(?document IN (:songText, :fangText))"
    assert full_document_filter in query

    graphs = {graph.identifier for graph in dataset.graphs()}
    assert graphs == {
        dataset.default_graph.identifier,
        namespace.recipe,
        namespace.note,
        namespace.fang,
    }
    assert set(dataset.default_graph.subject_objects(namespace.sourceDocument)) == {
        (namespace.recipe, namespace.songText),
        (namespace.note, namespace.songText),
        (namespace.fang, namespace.fangText),
    }

    blocks_by_variable = {
        "?occurrence": {"recipe": {"recipe"}, "note": {"note"}, "fang": {"fang"}},
        "?document": {"songText": {"recipe", "note"}, "fangText": {"fang"}},
    }
    checks = 0
    for variable, blocks in blocks_by_variable.items():
        for size in range(len(blocks) + 1):
            for selection in combinations(blocks, size):
                retained = set().union(*(blocks[block] for block in selection))
                filter_terms = ", ".join(f":{block}" for block in selection)
                profile_filter = f"FILTER({variable} IN ({filter_terms}))"
                profile_query = query.replace(full_document_filter, profile_filter)
                results = {
                    str(row.coding): (row.positive.toPython(), row.negative.toPython())
                    for row in dataset.query(profile_query)
                }
                expected = {
                    "strict": ("recipe" in retained, "fang" in retained),
                    "dissent-inclusive": (
                        "recipe" in retained,
                        bool({"note", "fang"} & retained),
                    ),
                }
                assert results == expected, (variable, selection, results, expected)
                checks += len(results)
    print(
        f"RDFLib {__version__}: validated the named graphs, source links, and {checks} SPARQL results."
    )


if __name__ == "__main__":
    main()
