"""Summaries of the frozen BLS OEWS national wage estimates."""

from __future__ import annotations

import hashlib
import json
import pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data" / "bls_oews_national.json"


def load(path: pathlib.Path = DATA):
    raw = path.read_bytes()
    doc = json.loads(raw)
    values = {}
    years = set()
    for resp in doc["responses"]:
        for series in resp["Results"]["series"]:
            sid = series["seriesID"]
            occ, dt = sid[-8:-2], sid[-2:]
            for obs in series["data"]:
                years.add(obs["year"])
                values.setdefault(occ, {})[doc["datatypes"][dt]] = float(obs["value"])
    return doc, values, sorted(years), hashlib.sha256(raw).hexdigest()


def run():
    doc, values, years, digest = load()
    names = doc["occupations"]
    all_median = values["000000"]["annual_median"]
    sec = values["151212"]
    table = {}
    for occ, v in values.items():
        table[occ] = {
            "name": names[occ],
            **v,
            "median_ratio_to_all_occupations": v["annual_median"] / all_median,
            "median_ratio_to_security_analysts": v["annual_median"] / sec["annual_median"],
        }
    monthly_claim = 1_000_000.0
    return {
        "data_sha256": digest,
        "fetched_at_utc": doc["fetched_at_utc"],
        "estimate_years": years,
        "table": table,
        "security_median_over_all": sec["annual_median"] / all_median,
        "security_median_over_software": sec["annual_median"] / values["151252"]["annual_median"],
        "security_p90_over_software_p90": sec["annual_p90"] / values["151252"]["annual_p90"],
        "claimed_annual_pay": 12 * monthly_claim,
        "claimed_over_security_p90": 12 * monthly_claim / sec["annual_p90"],
        "claimed_over_software_p90": 12 * monthly_claim / values["151252"]["annual_p90"],
    }
