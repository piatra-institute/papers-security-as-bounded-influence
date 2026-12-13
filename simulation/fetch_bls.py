"""Fetch national OEWS wage estimates from the BLS Public Data API (v1, no key).

Run once; the recorded analysis reads only the frozen file it writes.
Writes data/bls_oews_national.json (raw API responses plus request metadata)
and data/MANIFEST.json (SHA-256 and provenance). BLS data are in the public domain.

    uv run python fetch_bls.py
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import urllib.request
from datetime import datetime, timezone

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"

# SOC 2018 codes (six digits, no hyphen) for the national cross-industry estimates.
OCCUPATIONS = {
    "000000": "All occupations",
    "151212": "Information security analysts",
    "151299": "Computer occupations, all other",
    "151252": "Software developers",
    "151221": "Computer and information research scientists",
    "151241": "Computer network architects",
    "151244": "Network and computer systems administrators",
    "113021": "Computer and information systems managers",
}
# OEWS data-type codes.
DATATYPES = {
    "01": "employment",
    "04": "annual_mean",
    "11": "annual_p10",
    "12": "annual_p25",
    "13": "annual_median",
    "14": "annual_p75",
    "15": "annual_p90",
}


def series_id(occ: str, dt: str) -> str:
    # OE + U (not seasonally adjusted) + N (national) + area 0000000 + industry 000000 + SOC + datatype
    return f"OEUN0000000000000{occ}{dt}"


def fetch(ids: list[str]) -> dict:
    body = json.dumps({"seriesid": ids}).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (compatible; data-fetch)"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    DATA.mkdir(exist_ok=True)
    ids = [series_id(o, d) for o in OCCUPATIONS for d in DATATYPES]
    batches = [ids[i : i + 25] for i in range(0, len(ids), 25)]
    responses = [fetch(b) for b in batches]
    out = {
        "source": "U.S. Bureau of Labor Statistics, Occupational Employment and Wage Statistics (OEWS), national cross-industry estimates",
        "endpoint": API,
        "licence": "Public domain (U.S. federal government work)",
        "fetched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "occupations": OCCUPATIONS,
        "datatypes": DATATYPES,
        "series_ids": ids,
        "responses": responses,
    }
    path = DATA / "bls_oews_national.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {
        "files": {
            path.name: {
                "sha256": digest,
                "fetched_at_utc": out["fetched_at_utc"],
                "source": out["source"],
                "endpoint": API,
                "licence": out["licence"],
                "fetch_script": "fetch_bls.py",
            }
        }
    }
    (DATA / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print(path, digest)


if __name__ == "__main__":
    main()
