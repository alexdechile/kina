#!/usr/bin/env python3
"""Sincroniza data/kino_draws.json y data/latest_full.json desde la API oficial
de Lotería de Concepción (https://rckino.loteria.cl/api/sorteos).

Sin dependencias externas (solo stdlib Python 3).
"""
import json
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
DRAWS_FILE = DATA_DIR / "kino_draws.json"
LATEST_FILE = DATA_DIR / "latest_full.json"

API_URL = "https://rckino.loteria.cl/api/sorteos"
HEADERS = {"User-Agent": "Kina-Sync/2.0 (+https://github.com/alexdechile/kina)"}

VARIANT_NAMES = {
    0: "Kino",
    1: "ReKino",
    2: "RequeteKino",
    3: "Chao Jefe $2M",
    4: "Chao Jefe $3M",
    5: "Súper Combo Marraqueta",
}


def fetch_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_fecha(fecha_str: str) -> str:
    """Convierte 'DD/MM/YYYY' -> 'YYYY-MM-DD'."""
    return datetime.strptime(fecha_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")


def parse_bolitas(bolitas_str: str) -> list[int]:
    if not bolitas_str:
        return []
    nums = sorted({int(x.strip()) for x in bolitas_str.split(",") if x.strip().isdigit()})
    return nums


def extract_kino_draw(payload: dict) -> dict | None:
    info = payload.get("info") or {}
    resumen = info.get("resumen") or {}
    sorteo = resumen.get("numeroSorteo")
    fecha_raw = resumen.get("fechaSorteo")
    if not sorteo or not fecha_raw:
        return None
    for sec in info.get("secciones") or []:
        if sec.get("codigoVariante") == 0:
            nums = parse_bolitas(sec.get("bolitas", ""))
            if len(nums) == 14 and all(1 <= n <= 25 for n in nums):
                return {
                    "sorteo": int(sorteo),
                    "fecha": parse_fecha(fecha_raw),
                    "nums": nums,
                }
    return None


def extract_latest_full(payload: dict) -> dict:
    info = payload.get("info") or {}
    resumen = info.get("resumen") or {}
    variants = []
    kino_categorias = []
    for sec in info.get("secciones") or []:
        code = sec.get("codigoVariante")
        nums = parse_bolitas(sec.get("bolitas", ""))
        if code in VARIANT_NAMES and len(nums) == 14:
            variants.append({
                "code": code,
                "name": VARIANT_NAMES[code],
                "nums": nums,
                "desc": (sec.get("descripcion") or "").strip(),
                "mensaje": (sec.get("mensajeGanador") or "").strip(),
                "pozo": (sec.get("pozoEstimado") or "").strip(),
            })
        if code == 0:
            for cat in sec.get("categorias") or []:
                kino_categorias.append({
                    "nombre": cat.get("nombreCategoria", ""),
                    "ganadores": (cat.get("ganadores") or {}).get("cantidad", "0"),
                    "premioIndividual": cat.get("premioIndividual", "-"),
                    "premioTotal": cat.get("premioTotal", "-"),
                })
    return {
        "sorteo": int(resumen.get("numeroSorteo", 0)),
        "fecha": parse_fecha(resumen["fechaSorteo"]) if resumen.get("fechaSorteo") else "",
        "fechaProximoSorteo": resumen.get("fechaProximoSorteo", ""),
        "pozoTotal": resumen.get("pozoTotal", ""),
        "categorias": kino_categorias,
        "variantes": variants,
    }


def main() -> int:
    draws = json.loads(DRAWS_FILE.read_text(encoding="utf-8"))
    by_id = {int(d["sorteo"]): d for d in draws}
    max_existing = max(by_id.keys()) if by_id else 0

    print(f"Historial local: {len(draws)} sorteos (último: #{max_existing})")
    latest_payload = fetch_json(API_URL)
    info = latest_payload.get("info") or {}
    disponibles = sorted(int(x) for x in (info.get("sorteosDisponibles") or []))

    # Actualizar último sorteo completo (variantes + premios)
    latest_full = extract_latest_full(latest_payload)
    if latest_full["sorteo"]:
        LATEST_FILE.write_text(
            json.dumps(latest_full, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"latest_full.json actualizado (sorteo #{latest_full['sorteo']}, {len(latest_full['variantes'])} variantes)")

    # Buscar sorteos faltantes más nuevos que max_existing
    missing = [s for s in disponibles if s > max_existing]
    added = 0
    for s in missing:
        if s == latest_full["sorteo"]:
            payload = latest_payload
        else:
            payload = fetch_json(f"{API_URL}?sorteo={s}")
        rec = extract_kino_draw(payload)
        if rec:
            by_id[rec["sorteo"]] = rec
            added += 1
            print(f"  + Agregado sorteo #{rec['sorteo']} ({rec['fecha']}): {rec['nums']}")
        else:
            print(f"  ! Sorteo #{s} sin 14 bolitas válidas; omitido", file=sys.stderr)

    if added > 0:
        ordered = [by_id[k] for k in sorted(by_id.keys())]
        DRAWS_FILE.write_text(
            json.dumps(ordered, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        print(f"kino_draws.json actualizado: +{added} sorteos (total: {len(ordered)})")
    else:
        print("No hay sorteos nuevos que agregar.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
