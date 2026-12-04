#!/usr/bin/env python3
"""Sincroniza data/kino_draws.json, data/latest_full.json y data/picks_log.json
desde la API oficial de Lotería de Concepción (https://rckino.loteria.cl/api/sorteos).

Además gestiona el experimento de Accountability (Duelo 007):
- Evalúa automáticamente las jugadas selladas cuando aparece el resultado oficial.
- Genera y sella las 4 jugadas para el próximo sorteo (N+1) sin sobrescribir nunca
  jugadas ya selladas.

Sin dependencias externas (solo stdlib Python 3).
"""
import json
import random
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
DRAWS_FILE = DATA_DIR / "kino_draws.json"
LATEST_FILE = DATA_DIR / "latest_full.json"
PICKS_FILE = DATA_DIR / "picks_log.json"

API_URL = "https://rckino.loteria.cl/api/sorteos"
HEADERS = {"User-Agent": "Kina-Sync/2.1 (+https://github.com/alexdechile/kina)"}
CHILE_TZ = timezone(timedelta(hours=-3))

VARIANT_NAMES = {
    0: "Kino",
    1: "ReKino",
    2: "RequeteKino",
    3: "Chao Jefe $2M",
    4: "Chao Jefe $3M",
    5: "Súper Combo Marraqueta",
}

REF_PRIZES = {14: 1500000000, 13: 1500000, 12: 10000, 11: 3500, 10: 1000}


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
    return sorted({int(x.strip()) for x in bolitas_str.split(",") if x.strip().isdigit()})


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


# --- Generadores de estrategias para Duelo 007 (Accountability) ---

def originality_score(nums: list[int]) -> int:
    s = set(nums)
    score = 100
    for r in range(5):
        if all((r * 5 + c) in s for c in range(1, 6)):
            score -= 18
    for c in range(1, 6):
        if all((r * 5 + c) in s for r in range(5)):
            score -= 18
    d1 = sum(1 for n in (1, 7, 13, 19, 25) if n in s)
    d2 = sum(1 for n in (5, 9, 13, 17, 21) if n in s)
    if d1 == 5 or d2 == 5:
        score -= 18
    elif d1 == 4 and d2 == 4:
        score -= 10
    max_run = cur_run = 1
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1] + 1:
            cur_run += 1
            max_run = max(max_run, cur_run)
        else:
            cur_run = 1
    if max_run >= 7:
        score -= 35
    elif max_run == 6:
        score -= 24
    elif max_run == 5:
        score -= 14
    low12 = sum(1 for n in nums if n <= 12)
    if low12 >= 10:
        score -= 18
    elif low12 == 9:
        score -= 8
    if nums[-1] - nums[0] <= 17:
        score -= 12
    return max(0, min(100, score))


def weighted_pick(weights: dict[int, float], k: int = 14) -> list[int]:
    chosen = set()
    items = list(weights.items())
    total = sum(w for _, w in items)
    while len(chosen) < k:
        r = random.random() * total
        acc = 0.0
        for n, w in items:
            acc += w
            if acc >= r:
                chosen.add(n)
                break
    return sorted(chosen)


def generate_round_picks(draws: list[dict]) -> dict[str, list[int]]:
    pool = list(range(1, 26))

    # 1. Kina 007 Anti-Cliché
    best_bond, best_score = None, -1
    for _ in range(150):
        cand = sorted(random.sample(pool, 14))
        sc = originality_score(cand)
        if sc > best_score:
            best_score, best_bond = sc, cand
        if sc >= 95:
            break

    # 2. Azar Puro (benchmark)
    pick_random = sorted(random.sample(pool, 14))

    # 3. Team Calientes (ponderado por frecuencia histórica)
    freq = Counter(n for d in draws for n in d["nums"])
    w_hot = {n: float(max(1, freq[n])) ** 1.5 for n in pool}
    pick_hot = weighted_pick(w_hot, 14)

    # 4. Team Atrasados (ponderado por sorteos sin salir)
    last_idx = {n: -1 for n in pool}
    for idx, d in enumerate(reversed(draws)):  # idx=0 es el más reciente
        for n in d["nums"]:
            if last_idx[n] == -1:
                last_idx[n] = idx
    w_cold = {n: float(1 + max(0, last_idx[n])) for n in pool}
    pick_cold = weighted_pick(w_cold, 14)

    return {
        "bond": best_bond,
        "random": pick_random,
        "hot": pick_hot,
        "cold": pick_cold,
    }


def update_picks_log(draws: list[dict], latest_full: dict) -> bool:
    by_id = {int(d["sorteo"]): d for d in draws}
    max_sorteo = max(by_id.keys())
    next_sorteo = max_sorteo + 1

    if PICKS_FILE.exists():
        log = json.loads(PICKS_FILE.read_text(encoding="utf-8"))
    else:
        log = []

    changed = False

    # 1. Calificar rondas pendientes cuyo sorteo oficial ya salió
    for entry in log:
        s = int(entry["sorteo"])
        if entry.get("status") != "graded" and s in by_id:
            draw = by_id[s]
            official_set = set(draw["nums"])
            hits = {}
            prizes = {}
            for key, nums in entry["picks"].items():
                h = sum(1 for n in nums if n in official_set)
                hits[key] = h
                prizes[key] = REF_PRIZES.get(h, 0)
            entry["status"] = "graded"
            entry["result"] = {
                "fecha": draw["fecha"],
                "nums": draw["nums"],
                "hits": hits,
                "prizes": prizes,
            }
            changed = True
            print(f"  ✓ Sorteo #{s} calificado: {hits}")

    # 2. Sellar jugada para el próximo sorteo (next_sorteo) si aún no existe
    existing_sorteos = {int(e["sorteo"]) for e in log}
    if next_sorteo not in existing_sorteos:
        picks = generate_round_picks(draws)
        now_iso = datetime.now(CHILE_TZ).isoformat(timespec="seconds")
        log.append({
            "sorteo": next_sorteo,
            "fechaEstimada": latest_full.get("fechaProximoSorteo", ""),
            "sealed_at": now_iso,
            "status": "pending",
            "picks": picks,
            "result": None,
        })
        changed = True
        print(f"  🔒 Jugadas selladas para próximo sorteo #{next_sorteo} ({now_iso})")

    if changed or not PICKS_FILE.exists():
        log.sort(key=lambda e: int(e["sorteo"]))
        PICKS_FILE.write_text(
            json.dumps(log, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return changed


def main() -> int:
    draws = json.loads(DRAWS_FILE.read_text(encoding="utf-8"))
    by_id = {int(d["sorteo"]): d for d in draws}
    max_existing = max(by_id.keys()) if by_id else 0

    print(f"Historial local: {len(draws)} sorteos (último: #{max_existing})")
    latest_payload = fetch_json(API_URL)
    info = latest_payload.get("info") or {}
    disponibles = sorted(int(x) for x in (info.get("sorteosDisponibles") or []))

    latest_full = extract_latest_full(latest_payload)
    if latest_full["sorteo"]:
        LATEST_FILE.write_text(
            json.dumps(latest_full, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"latest_full.json actualizado (sorteo #{latest_full['sorteo']}, {len(latest_full['variantes'])} variantes)")

    missing = [s for s in disponibles if s > max_existing]
    added = 0
    for s in missing:
        payload = latest_payload if s == latest_full["sorteo"] else fetch_json(f"{API_URL}?sorteo={s}")
        rec = extract_kino_draw(payload)
        if rec:
            by_id[rec["sorteo"]] = rec
            added += 1
            print(f"  + Agregado sorteo #{rec['sorteo']} ({rec['fecha']}): {rec['nums']}")
        else:
            print(f"  ! Sorteo #{s} sin 14 bolitas válidas; omitido", file=sys.stderr)

    ordered = [by_id[k] for k in sorted(by_id.keys())]
    if added > 0:
        DRAWS_FILE.write_text(
            json.dumps(ordered, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        print(f"kino_draws.json actualizado: +{added} sorteos (total: {len(ordered)})")
    else:
        print("No hay sorteos nuevos que agregar.")

    # Actualizar Duelo 007 / Accountability
    update_picks_log(ordered, latest_full)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
