#!/usr/bin/env python3
"""Sincroniza data/loto_draws.json y data/loto_latest.json desde la API JSON
de Polla Chilena de Beneficencia (https://www.polla.cl/es/get/draw/with/prizes).

Por defecto descarga solo los sorteos nuevos desde el último guardado en local.
Si aún no existe data/loto_draws.json, descarga una semilla inicial reciente
(ej. --seed-pages 15 = hasta 300 sorteos oficiales, ~2 años).

Sin dependencias externas (solo stdlib Python 3).
"""
import argparse
import json
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
DRAWS_FILE = DATA_DIR / "loto_draws.json"
LATEST_FILE = DATA_DIR / "loto_latest.json"

API_URL = "https://www.polla.cl/es/get/draw/with/prizes"
GAME_ID = "5271"
PAGE_SIZE = 20
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Content-Type": "application/json; charset=utf-8",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}

CAT_NAMES = {
    1: "Loto (6 aciertos)",
    2: "Súper Quina (5 + comodín)",
    3: "Quina (5 aciertos)",
    4: "Súper Cuaterna (4 + comodín)",
    5: "Cuaterna (4 aciertos)",
    6: "Súper Terna (3 + comodín)",
    7: "Terna (3 aciertos)",
    8: "Súper Dupla (2 + comodín)",
    9: "Recargado (6 aciertos)",
    11: "Revancha (6 aciertos)",
    12: "Desquite (6 aciertos)",
}


def fmt_clp(amount: int | float | None) -> str:
    if not amount:
        return "-"
    return "$" + f"{int(round(amount)):,}".replace(",", ".")


def parse_fecha(fecha_str: str) -> str:
    """Convierte 'DD/MM/YYYY' -> 'YYYY-MM-DD'."""
    if "/" in fecha_str:
        return datetime.strptime(fecha_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    return fecha_str.strip()


def fetch_page(page: int, num_draws: int = PAGE_SIZE, timeout: int = 25) -> dict:
    payload = {
        "gameId": GAME_ID,
        "numDraws": num_draws,
        "extraArgs": {"currentPage": page},
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=HEADERS,
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_results_ordered(raw_results: list[dict]) -> list[int]:
    ordered = sorted(raw_results, key=lambda x: int(x.get("order", 0)))
    nums = []
    for item in ordered:
        val = str(item.get("number", "")).strip()
        if val.isdigit():
            nums.append(int(val))
    return nums


def extract_draw_record(draw: dict) -> dict | None:
    raw = draw.get("results")
    if not raw or len(raw) < 7:
        return None
    nums_all = parse_results_ordered(raw)
    if len(nums_all) < 7:
        return None
    main = sorted(set(nums_all[:6]))
    comodin = nums_all[6]
    if len(main) != 6 or not all(1 <= n <= 41 for n in main) or not (1 <= comodin <= 41):
        return None
    sorteo = draw.get("drawNumber")
    fecha_raw = draw.get("drawDate")
    if not sorteo or not fecha_raw:
        return None
    return {
        "sorteo": int(sorteo),
        "fecha": parse_fecha(fecha_raw),
        "nums": main,
        "comodin": comodin,
    }


def extract_latest_full(draw: dict, next_draw: dict | None = None) -> dict:
    nums_all = parse_results_ordered(draw.get("results") or [])
    variantes = []
    if len(nums_all) >= 7:
        variantes.append({
            "key": "loto",
            "name": "Loto Clásico",
            "nums": sorted(nums_all[0:6]),
            "comodin": nums_all[6],
        })
    if len(nums_all) >= 13:
        variantes.append({
            "key": "recargado",
            "name": "Recargado",
            "nums": sorted(nums_all[7:13]),
        })
    if len(nums_all) >= 19:
        variantes.append({
            "key": "revancha",
            "name": "Revancha",
            "nums": sorted(nums_all[13:19]),
        })
    if len(nums_all) >= 25:
        variantes.append({
            "key": "desquite",
            "name": "Desquite",
            "nums": sorted(nums_all[19:25]),
        })

    jubilazos = []
    sub_cats = draw.get("subgameCats") or []
    idx = 25
    j_num = 1
    while idx + 6 <= len(nums_all) and j_num <= 10:
        monto = sub_cats[j_num - 1] if j_num - 1 < len(sub_cats) else 0
        jubilazos.append({
            "name": f"Jubilazo {j_num}",
            "nums": sorted(nums_all[idx:idx + 6]),
            "monto": fmt_clp(monto) if monto else "",
        })
        idx += 6
        j_num += 1

    categorias = []
    pozos_sum = 0
    for p in draw.get("prizes") or []:
        cat_cd = (p.get("id") or {}).get("categoryCd")
        if cat_cd in CAT_NAMES:
            winners = int(p.get("winners") or 0)
            divident = int(p.get("divident") or 0)
            jackpot = int(p.get("jackpot") or 0)
            pozos_sum += jackpot
            categorias.append({
                "code": cat_cd,
                "nombre": CAT_NAMES[cat_cd],
                "ganadores": str(winners),
                "premioIndividual": fmt_clp(divident) if divident > 0 else "-",
                "pozo": fmt_clp(jackpot) if jackpot > 0 else "-",
            })

    fecha_prox = ""
    if next_draw and next_draw.get("drawDate"):
        fecha_prox = next_draw.get("drawDate", "")

    return {
        "sorteo": int(draw.get("drawNumber", 0)),
        "fecha": parse_fecha(draw["drawDate"]) if draw.get("drawDate") else "",
        "fechaProximoSorteo": fecha_prox,
        "pozoTotal": fmt_clp(pozos_sum) if pozos_sum else "",
        "categorias": categorias,
        "variantes": variantes,
        "jubilazos": jubilazos,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza sorteos oficiales de Loto Chile.")
    parser.add_argument(
        "--seed-pages",
        type=int,
        default=15,
        help="Páginas máximas a descargar si no hay historial local (20 sorteos/página).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.7,
        help="Pausa en segundos entre páginas consecutivas.",
    )
    args = parser.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DRAWS_FILE.exists():
        draws = json.loads(DRAWS_FILE.read_text(encoding="utf-8"))
    else:
        draws = []

    by_id = {int(d["sorteo"]): d for d in draws}
    max_existing = max(by_id.keys()) if by_id else 0
    print(f"Loto historial local: {len(draws)} sorteos (último: #{max_existing})")

    max_pages = args.seed_pages if not draws else 10
    added = 0
    latest_draw_obj = None
    next_draw_obj = None

    for page in range(1, max_pages + 1):
        if page > 1:
            time.sleep(args.delay)
        data = fetch_page(page)
        results = data.get("results") or []
        if not results:
            break

        page_has_new = False
        reached_existing = False
        for item in results:
            s_num = item.get("drawNumber")
            has_results = bool(item.get("results") and len(item.get("results")) >= 7)
            if not has_results:
                if next_draw_obj is None and s_num:
                    next_draw_obj = item
                continue
            if latest_draw_obj is None:
                latest_draw_obj = item
            rec = extract_draw_record(item)
            if not rec:
                continue
            if rec["sorteo"] <= max_existing:
                reached_existing = True
                continue
            by_id[rec["sorteo"]] = rec
            added += 1
            page_has_new = True

        s_nums = [int(x["drawNumber"]) for x in results if x.get("drawNumber")]
        rng = f"{max(s_nums)}..{min(s_nums)}" if s_nums else "-"
        print(f"  página {page:02d} ({rng}): +{sum(1 for s in s_nums if s > max_existing and s in by_id)} nuevos")

        if max_existing > 0 and reached_existing:
            break
        if max_existing > 0 and not page_has_new and page >= 2:
            break

    if latest_draw_obj is not None:
        latest_full = extract_latest_full(latest_draw_obj, next_draw_obj)
        LATEST_FILE.write_text(
            json.dumps(latest_full, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"loto_latest.json actualizado (sorteo #{latest_full['sorteo']}, "
            f"{len(latest_full['variantes'])} variantes, {len(latest_full['jubilazos'])} jubilazos)"
        )

    if added > 0 or not DRAWS_FILE.exists():
        ordered = [by_id[k] for k in sorted(by_id.keys())]
        DRAWS_FILE.write_text(
            json.dumps(ordered, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )
        print(f"loto_draws.json actualizado: +{added} sorteos (total: {len(ordered)})")
    else:
        print("Loto: sin sorteos nuevos que agregar.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
