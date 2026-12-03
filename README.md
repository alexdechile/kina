# Kina — Kino (Chile): investigación + app de combinaciones (sin falsas promesas)

## Qué encontré en repos y fuentes

Sí, hay datos recopilados de Kino, tanto en repos de terceros como en una **planilla oficial**:

- **Fuente oficial (la mejor):** Lotería de Concepción publica el histórico completo en
  `https://estkino.loteria.cl/api/estadistica/download` (xlsx, 3,7 MB, hoja "Kino") y una API JSON de sorteos
  recientes en `https://rckino.loteria.cl/api/sorteos` (hasta sorteo 3313, 02-12-2026).
  Ambas respondieron OK desde este entorno. La planilla contiene **3.314 filas**: 799 de formato antiguo de
  15 números (1990-2005) y **2.515 del formato actual de 14 números** (sorteo 799, 08-01-2006 → sorteo 3313,
  02-12-2026). Numeración consecutiva, 14 números únicos del 1 al 25 por sorteo.
- **Repo con dataset + dashboard:** [jmryanez/kino-chile-analisis](https://github.com/jmryanez/kino-chile-analisis) —
  usa la misma planilla oficial; su CSV de frecuencias coincide **exactamente** con el dataset extraído aquí
  (0 discrepancias sobre 2.497 sorteos). Incluye dashboard (GitHub Pages) y prueba χ² (p≈0,97).
- **Repos de scraping (sin dataset propio):**
  - [77ruben/kino-scraper](https://github.com/77ruben/kino-scraper) — scraper de resultadoskinochile.com (~1.700 sorteos, dic 2012–may 2026).
  - [Alejandroguerra/loterias-chile-bot](https://github.com/Alejandroguerra/loterias-chile-bot) — "predicción" para Loto y Kino; no recomendado (el azar no predice).
  - [lucasmelo201009-sys/LOTO-KINO-CHILE](https://github.com/lucasmelo201009-sys/LOTO-KINO-CHILE) — solo un index.html.
- **Otros:** [gntouts/opap](https://github.com/gntouts/opap) es de **OTRO** Kino (OPAP, Grecia), no de Chile.

## Verificación estadística (dataset propio, 2.515 sorteos)

- χ² = 12,5 con 24 gl → **p ≈ 0,97**: compatible con sorteo uniforme. No hay sesgo detectable.
- Suma media por sorteo: ~167; pares promedio: ~7 de 14.
- Conclusión honesta: **el historial no predice nada**. Los "calientes", "atrasados" y patrones son ruido.

## La app (`index.html`)

Una sola página, offline, sin dependencias, con los **2.515 sorteos oficiales embebidos**:

1. **Historial**: tabla con búsqueda por Nº de sorteo y "mostrar 100 más".
2. **Estadísticas**: frecuencia 1-25 con χ² y p-valor, más/menos frecuentes, suma media, pares promedio, atraso.
3. **Combinaciones**: 4 criterios (aleatoria, balanceada, más frecuentes, más atrasados); cada tarjeta aclara que
   **no mejora la probabilidad** (todas valen 1 / 4.457.400).
4. **Comprobar tu jugada**: compara contra el último sorteo (categoría 14/13/12/11/10) y contra el historial completo.

## Archivos

- `index.html` — la app final (datos oficiales embebidos).
- `app_template.html` — plantilla editable (sin datos); reconstruir con `build` equivalente.
- `data/kino_draws.json` — dataset oficial completo (2.515 sorteos).
- `analysis.py` — estadísticas descriptivas del dataset (Python 3, sin dependencias).
- `kina_app.png` — captura.

## Nota de fuentes

La planilla oficial declara que sus resultados "no son oficiales" y que los oficiales son los publicados en
agencias. Antes de reclamar premios, verificar siempre en loteria.cl o en la agencia. Juego responsable.