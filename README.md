# Ingredient roles in Chinese formula archives

The same ingredient may have different roles in different formulas. A catalogue can preserve each attribution yet give the wrong impression if a reader takes an index of individual roles for a second text attesting a complete formula. This repository reconstructs the evidence behind both readings.

![Role comparison between Ma Huang Tang and Ding Chuan Tang](figures/excerpt.png)

## What can be recovered after one attributed text disappears?

| Request | Total | Together in one formula | Within one text | Across texts |
|---|---:|---:|---:|---:|
| Complete role list | 112 | 2 | 6 | 32 |
| Three distinct ingredient–role pairs | 5,887 | 194 | 917 | 2,547 |

These counts refer to the published catalogue. The unit lost is a text in every column. Requiring the editor to take whole formulas instead of individual entries makes 22 of the 32 pooled lists attainable. Statements about the catalogue concern recorded attributions and wording. No inference about treatment follows.

## Reproduction

Use CPython 3.12 with assertions enabled. Dependencies are pinned in `requirements.txt`. Once the packages are installed the checks run offline. A full run uses pdfLaTeX with the standard graphics, colour, mathematics and Latin Modern packages. Poppler's `pdftoppm` is optional for PNG previews. The figures in `figures/` are also available as vector PDFs.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduce.py --quick
.venv/bin/python reproduce.py
```

Use `--no-figures` to run all calculations without TeX. The driver checks `SHA256SUMS` and runs in a new directory outside the checkout. The first line of output identifies it. An explicit `--out ../new-run` chooses another unused path. The file `run.json` there records each command and its output.

For an individual concordance, compare these two commands.

```sh
.venv/bin/python concordance.py --formula ma_huang_tang --policy row --loss 1
.venv/bin/python concordance.py --formula ma_huang_tang --policy formula --loss 1
```

Entry selection returns a cost of two together with the witnesses. Selection at formula level returns `null`. The role of Xing Ren rules out taking the entire second formula. Costs count the works excerpted, irrespective of how many rows are kept from each.

## Evidence and checks

| Question | Code or input | Reference result |
|---|---|---|
| Do the two exports agree? | `export_rdf.py --verify`, `cross_export.rq` | 1,502 named graphs. One disagreement among 751 matched records, Ze Xie in Zhu Ling Tang. |
| Which roles occur together? | `context.py` | `results/context.json` gives joint attestations and individual deletions for all 32 text keys. |
| What may an editor keep? | `concordance.py` | `results/audit.json` and `results/plans.json` include the four policies, missing locators and a grid of 64 combinations. Dynamic programming and the integer program are compared on 1,792 full-list instances. |
| Can the cited records be retrieved? | `roles.rq`, `certify.py` | SPARQL retrieves all 751 pointers. The 450 feasible certificates are replayed over 44,223 maximal losses. |
| Does an editorial doubt count as dissent? | [Historical readings and locators](case/README.md), `case/check_sparql.py` | 24 evaluations with two readings of the note and two quotation units. |
| Does the distinction recur in dated data? | `registry.py` | `results/registry.json` contains results for three literal normalization conventions. |
| How are the plots made? | `draw.py` | `excerpt`, `coverage`, `context` and `grid` use the delivered data and native TeX text. |

## Sources and reuse

* **Bencaodian Editorial / 本草典编辑部.** [Bencao Dian, version 1](https://bencaodian.org/en/about/data/), 17 April 2026. The two JSON exports, RDF conversion, formula-based derived data and corresponding figures are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [attribution and changes](data/bencaodian-v1/LICENSE.md).
* **Department of Health and Chinese Medicine Council of Hong Kong.** The [archive notes](data/hk-pcm/README.md) identify the four public XML snapshots, access terms, checksums and download procedure. This repository distributes only counts of within-identifier equality patterns from that source. To verify them against the originals, run `.venv/bin/python registry.py --raw /path/to/compressed-xml`.
* The received *Shang Han Lun*, the note by Lin Yi and colleagues and Fang Youzhi's commentary are identified individually in the [source notes](case/README.md).

Third-party material retains its own terms. The data licence above concerns the indicated catalogue material.
