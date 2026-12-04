# Kina — Kino (Chile): historial oficial, Cartón 5×5 y Laboratorio sin humo

Aplicación web estática, **PWA instalable y 100% offline**, construida con los resultados oficiales de **Kino (Lotería de Concepción)** y enfocada en transparencia matemática: **el historial no predice sorteos futuros**.

## Qué incluye Kina v2

1. **Cartón interactivo 5×5 & Mis Cartones (`localStorage`):**
   - Marca tus 14 números tocando la grilla 1–25, pega texto o carga desde un link compartido (`#j=...`).
   - Comprueba al instante contra el último sorteo y **todas sus variantes** (Kino, ReKino, RequeteKino, Chao Jefe $2M, Chao Jefe $3M y Súper Combo Marraqueta).
   - **Medidor de Originalidad (Anti-Cliché):** detecta filas/columnas/diagonales completas, secuencias largas y sesgo a fechas 1–12. No mejora la chance de ganar, pero reduce el riesgo de compartir el pozo.
   - **Backtesting con dinero real:** compara tu jugada contra los **2.515+ sorteos históricos** (2006–presente) estimando gasto vs. premios recuperados.
2. **🏆 Duelo 007 (Accountability en Vivo sellado en Git):**
   - Antes de cada sorteo, `sync.py` sella públicamente en `data/picks_log.json` 4 combinaciones (*Kina 007 Anti-Cliché*, *Azar Puro*, *Team Calientes* y *Team Atrasados*).
   - Tras cada sorteo oficial, GitHub Actions las califica automáticamente, actualiza el marcador acumulado y sella el siguiente sorteo, con historial 100% auditable en GitHub.
3. **Sorteos & Variantes:**
   - Último sorteo oficial completo con pozo estimado, ganadores y premios por categoría.
   - Historial completo buscable por Nº de sorteo, fecha o número específico.
3. **Generador de combinaciones:**
   - 5 criterios: *Anti-Cliché (recomendado)*, *Aleatoria pura*, *Balanceada*, *Más frecuentes* y *Más atrasados* (aclarando siempre que todas tienen probabilidad exacta `1 / 4.457.400`).
4. **Laboratorio Monte Carlo:**
   - Simula 1 a 500 años de juego (156 sorteos/año) usando la distribución hipergeométrica exacta de Kino, con gráfico SVG de dinero gastado vs. recuperado y simulador geométrico *"¿cuántos años hasta acertar 14?"*.
5. **Estadísticas descriptivas:**
   - Filtro por período (todo, 5 años, 1 año, últimos 100 sorteos), frecuencias 1–25 con prueba χ² y p-valor, histograma SVG de sumas (media teórica `182,0`) y atrasos actuales.
6. **Auto-sync en la nube (GitHub Actions + GitHub Pages):**
   - `sync.py` consulta `https://rckino.loteria.cl/api/sorteos`, agrega sorteos nuevos, reconstruye `index.html` y despliega automáticamente después de cada sorteo (miércoles, viernes y domingo).

## Archivos del repositorio

- `index.html` — App final lista para abrir o desplegar (datos embebidos).
- `app_template.html` — Plantilla editable de la app v2.
- `sync.py` — Sincronizador oficial sin dependencias (Python 3 stdlib).
- `build.py` — Embebe `data/kino_draws.json` y `data/latest_full.json` en `index.html`.
- `analysis.py` — Estadísticas descriptivas en consola (Python 3 stdlib).
- `manifest.json`, `sw.js`, `icon.svg` — Soporte PWA e instalación offline.
- `.github/workflows/sync-and-deploy.yml` — Sincronización programada y despliegue a GitHub Pages.
- `data/kino_draws.json` — Histórico oficial (2.515 sorteos, 08-01-2006 → presente).
- `data/latest_full.json` — Último sorteo con premios y 6 variantes oficiales.
- `data/picks_log.json` — Registro público e inmutable del Duelo 007 (jugadas selladas antes de cada sorteo + resultados).

## Uso local

```bash
python3 sync.py      # Trae sorteos nuevos desde rckino.loteria.cl
python3 build.py     # Regenera index.html
python3 analysis.py  # Reporte estadístico rápido en consola
```

## Nota de fuentes y juego responsable

Los resultados oficiales son los publicados por **Lotería de Concepción** en [loteria.cl](https://www.loteria.cl/juegos/kino/) y agencias autorizadas. Antes de reclamar premios, verifica siempre en la fuente oficial. Juego responsable (ayuda gratuita en Chile: `800 200 818`).
