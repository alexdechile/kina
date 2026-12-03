#!/usr/bin/env python3
"""Construye index.html a partir de app_template.html + data/kino_draws.json.

Los datos se embeben compactamente como filas [sorteo, fecha, [números]].
El resultado es index.html (sin internet, una sola página).
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

def main():
    tmpl = (BASE / "app_template.html").read_text(encoding="utf-8")
    draws = json.loads((BASE / "data" / "kino_draws.json").read_text(encoding="utf-8"))
    # data está en orden ascendente; la app espera primero el más reciente
    rows = [[d["sorteo"], d["fecha"], d["nums"]] for d in reversed(draws)]
    data = json.dumps(rows, separators=(",", ":"))
    out = tmpl.replace("__DATA__", data)
    (BASE / "index.html").write_text(out, encoding="utf-8")
    print(f"index.html generado ({len(rows)} sorteos, {len(out)} bytes)")

if __name__ == "__main__":
    main()
