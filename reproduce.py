"""Reproduce results in a fresh directory, without altering archived evidence."""

import argparse, gzip, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

TESTS = [
    "export_rdf.py --verify",
    "case/check_sparql.py",
    "concordance.py",
    "context.py",
    "certify.py",
    "registry.py",
]


def main():
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path)
    p.add_argument(
        "--quick", action="store_true", help="Skip rendering and any runtime benchmark."
    )
    p.add_argument(
        "--no-figures",
        action="store_true",
        help="Run the complete analysis without pdfLaTeX.",
    )
    args = p.parse_args()
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, f = row.split("  ", 1)
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == digest, f
    dst = (
        args.out.resolve()
        if args.out
        else Path(tempfile.mkdtemp(prefix="audit-")) / "run"
    )
    if dst.is_relative_to(ROOT):
        raise ValueError("Choose a new destination outside the checkout")
    print("New output directory", dst, flush=True)
    shutil.copytree(
        ROOT,
        dst,
        ignore=shutil.ignore_patterns(
            ".git", ".venv", "venv", "__pycache__", "figures", "results"
        ),
    )
    (dst / "results").mkdir()
    log = []

    def run(command):
        proc = subprocess.run(
            [sys.executable] + command.split(),
            cwd=dst,
            check=True,
            text=True,
            capture_output=True,
            env=dict(
                os.environ,
                OPENBLAS_NUM_THREADS="1",
                PYTHONDONTWRITEBYTECODE="1",
                MPLCONFIGDIR=str(dst / "cache"),
            ),
        )
        print(command, proc.stdout[:110].strip(), flush=True)
        log.append([command, proc.stdout])
        (dst / "run.json").write_text(json.dumps(log, indent=2))

    for c in TESTS:
        run(c)
    for f in (ROOT / "results").glob("*.json"):

        a, b = (json.loads((r / "results" / f.name).read_text()) for r in (ROOT, dst))
        assert a == b, f.name
        print("Checked", f.name, flush=True)
    src = "data/bencaodian-v1/occurrences.nq.gz"
    assert gzip.decompress((ROOT / src).read_bytes()) == gzip.decompress(
        (dst / src).read_bytes()
    )
    if not args.quick and not args.no_figures:
        run("draw.py")
    print("Checks passed.")


if __name__ == "__main__":
    main()
