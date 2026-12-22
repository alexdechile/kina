#!/usr/bin/env python3
"""Construye index.html a partir de app_template.html + data/*.json.

Los datos se embeben compactamente para que index.html funcione 100% offline.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read_json_or(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def main():
    tmpl = (BASE / "app_template.html").read_text(encoding="utf-8")
    draws = read_json_or(BASE / "data" / "kino_draws.json", [])
    # data está en orden ascendente; la app espera primero el más reciente
    rows = [[d["sorteo"], d["fecha"], d["nums"]] for d in reversed(draws)]
    data = json.dumps(rows, separators=(",", ":"))

    latest_full = read_json_or(BASE / "data" / "latest_full.json", {})
    latest_json = json.dumps(latest_full, ensure_ascii=False, separators=(",", ":"))

    picks_log = read_json_or(BASE / "data" / "picks_log.json", [])
    picks_json = json.dumps(picks_log, ensure_ascii=False, separators=(",", ":"))

    loto_draws = read_json_or(BASE / "data" / "loto_draws.json", [])
    loto_rows = [
        [d["sorteo"], d["fecha"], d["nums"], d["comodin"]]
        for d in reversed(loto_draws)
    ]
    loto_data = json.dumps(loto_rows, separators=(",", ":"))

    loto_latest = read_json_or(BASE / "data" / "loto_latest.json", {})
    loto_latest_json = json.dumps(loto_latest, ensure_ascii=False, separators=(",", ":"))

    out = (
        tmpl.replace("__DATA__", data)
        .replace("__LATEST__", latest_json)
        .replace("__PICKS__", picks_json)
        .replace("__LOTO_DATA__", loto_data)
        .replace("__LOTO_LATEST__", loto_latest_json)
    )
    (BASE / "index.html").write_text(out, encoding="utf-8")
    print(
        f"index.html generado ({len(rows)} sorteos Kino, {len(loto_rows)} sorteos Loto, "
        f"{len(picks_log)} rondas Duelo 007, {len(out):,} bytes)"
    )


if __name__ == "__main__":
    main()
