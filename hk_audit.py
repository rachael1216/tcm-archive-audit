"""Inspect dated rows from the official English pCm registration archive."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import re
from unicodedata import normalize
from xml.etree import ElementTree

DATA = Path(__file__).resolve().parent / "data" / "hk-pcm"
STAMP_HASH = {
    "20201231-1118": "de90455d05b7c77a75a6e54b01a4a96ec7bac8ae1df7364dace9f3e18ede91a7",
    "20221230-1036": "61bec9ea982d1156da9afe60830921f4611729a8f383c17b3550b102f34facae",
    "20241231-1023": "0e23c2f23f3f6f364b5e79cab1c4939ad3053085b777a463a5ebb75ad62c8879",
    "20261130-1055": "77dbff6f8bdbf172f4a06e799ba00197ff0b4d6eed8cb4603c001da7c1aba420",
}


def snapshots():
    history = defaultdict(dict)
    sizes = []
    for time, expected in STAMP_HASH.items():
        raw = gzip.decompress((DATA / (time + ".xml.gz")).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == expected
        root = ElementTree.fromstring(raw)
        eligible = set()
        observed = {}
        all_rows = root.findall("./contents/pcm")
        for row in all_rows:
            key = row.get("pcmNo", "").strip()
            if not re.fullmatch(r"HKC-\d{5}", key):
                continue
            assert key not in eligible, (key, time)
            eligible.add(key)
            holder = " ".join(
                normalize("NFKC", row.get("regHolderApplicant", "")).split()
            ).casefold()
            if holder:
                observed[key] = holder
                history[key][time] = holder
        sizes.append(
            {
                "stamp": time,
                "document_date": root.findtext("revisedDate"),
                "xml_rows": len(all_rows),
                "hkc_rows": len(eligible),
                "missing_holder": len(eligible) - len(observed),
            }
        )
    return history, sizes
