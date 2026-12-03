#!/usr/bin/env python3
"""Análisis descriptivo del historial oficial de Kino (Lotería de Concepción).

Lee data/kino_draws.json (2.515 sorteos, sorteo 799→3313, 08-01-2006 → 02-12-2026,
14 números del 1 al 25 por sorteo) e imprime estadísticas descriptivas.

ADVERTENCIA: todo es descriptivo/retrospectivo. Cada sorteo es independiente;
el pasado NO predice el futuro. No hay "números calientes" ni "atrasados".
"""
import json
import math
from pathlib import Path
from collections import Counter

DATA = Path(__file__).resolve().parent / "data" / "kino_draws.json"


def chi2sf(x, df):
    """Aproximación Wilson-Hilferty del p-valor de chi-cuadrado (orientativo)."""
    z = math.pow(x / df, 1 / 3) - (1 - 2 / (9 * df))
    s = math.sqrt(2 / (9 * df))
    return 1 - 0.5 * (1 + math.erf(z / (s * math.sqrt(2))))


def main():
    draws = json.loads(DATA.read_text(encoding="utf-8"))
    # draws: list of {"sorteo":..,"fecha":"YYYY-MM-DD","numbers":[14]}
    n = len(draws)
    flat = [num for d in draws for num in d["nums"]]
    freq = Counter(flat)
    exp = n * 14 / 25

    print(f"Sorteos analizados: {n}")
    print(f"Rango: {draws[0]['fecha']} → {draws[-1]['fecha']}")
    print(f"Números sorteados en total: {len(flat)} (esperado: {n*14})")
    print(f"Esperado por número (azar uniforme): {exp:.1f}")
    print()

    chi = sum((freq[i] - exp) ** 2 / exp for i in range(1, 26))
    p = chi2sf(chi, 24)
    print(f"Chi-cuadrado = {chi:.1f} (gl=24), p ≈ {p:.3f}  →  "
          + ("compatible con azar uniforme (no se detecta sesgo)" if p > 0.05
             else "desviación detectable (revisar muestra)"))
    print()

    ranked = sorted(range(1, 26), key=lambda i: freq[i], reverse=True)
    print("Más frecuentes:", ", ".join(f"{i} ({freq[i]})" for i in ranked[:5]))
    print("Menos frecuentes:", ", ".join(f"{i} ({freq[i]})" for i in ranked[-3:]))
    print("Nunca salieron:", [i for i in range(1, 26) if freq[i] == 0] or "(ninguno)")
    print()

    sums = [sum(d["nums"]) for d in draws]
    pares = [sum(1 for x in d["nums"] if x % 2 == 0) for d in draws]
    print(f"Suma media del sorteo: {sum(sums)/n:.1f} (mín {min(sums)}, máx {max(sums)})")
    print(f"Pares promedio por sorteo: {sum(pares)/n:.1f} de 14")
    print()

    # atraso: sorteos desde última aparición
    last_seen = {}
    for idx, d in enumerate(draws):
        for num in d["nums"]:
            last_seen[num] = idx
    atraso = sorted(range(1, 26), key=lambda i: last_seen[i])
    print("Mayor atraso (nº → sorteos sin salir):",
          ", ".join(f"{i} ({n - last_seen[i]})" for i in atraso[:6]))
    print()
    print("Combinaciones de 14 números posibles: 4.457.400 (1 en 4.457.400 de acertar las 14).")
    print("NOTA: esto es solo descripción del historial pasado; no predice sorteos futuros.")


if __name__ == "__main__":
    main()
