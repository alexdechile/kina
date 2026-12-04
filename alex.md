# Kina — Bitácora del Proyecto (`alex.md`)

## Último Realizado

- **Duelo 007 & Accountability en Vivo (2026-12-03):**
  - Nuevo registro público inmutable `data/picks_log.json`: antes de cada sorteo, `sync.py` sella automáticamente 4 jugadas (`✨ Kina 007 Anti-Cliché`, `🎲 Azar Puro`, `🔥 Team Calientes` y `⏳ Team Atrasados`) y las califica solas apenas aparece el resultado oficial en la API de Lotería.
  - Inaugurado sellando el próximo sorteo **#3314** (`4 de diciembre 2026`), sin datos inventados del pasado.
  - Nueva pestaña **🏆 Duelo 007** con marcador acumulado, bitácora transparente sorteo a sorteo y enlace directo para auditar los commits de `data/picks_log.json` en GitHub.
  - Rediseño **Tropical / Duolingo** + 4 ilustraciones vectoriales estilo **James Bond en el casino**, botón **Buy Me a Coffee** en header y footer, y disclaimer legal chileno (Ley N° 19.039, Ley N° 19.628 / N° 21.719 de privacidad total y pacto de donación a la Teletón).

- **Kina v2 (2026-12-03):**
  - **Auto-sync oficial (`sync.py`):** consulta `https://rckino.loteria.cl/api/sorteos` (y `?sorteo=<N>` para sorteos faltantes), actualiza `data/kino_draws.json` y guarda `data/latest_full.json` con premios y las 6 variantes oficiales (Kino, ReKino, RequeteKino, Chao Jefe $2M, Chao Jefe $3M y Súper Combo Marraqueta).
  - **CI/CD en la nube (`.github/workflows/sync-and-deploy.yml`):** cron automático después de cada sorteo (miércoles, viernes y domingo), reconstrucción de `index.html`, validación estadística y despliegue automático a GitHub Pages.
  - **App v2 (`app_template.html` → `index.html`) + PWA (`manifest.json`, `sw.js`, `icon.svg`):**
    - Cartón interactivo táctil 5×5 con resaltado de aciertos en verde, copiar y compartir por link (`#j=...`).
    - **Mis Cartones** persistidos en `localStorage` con revisión automática contra el último sorteo y sus 6 variantes.
    - **Medidor de Originalidad (Anti-Cliché)** para reducir la probabilidad de compartir pozo.
    - **Backtesting histórico con dinero real** (y corrección del bug previo de `best`, que calculaba la moda en lugar del máximo).
    - **Simulador Monte Carlo** (años simulados + cálculo geométrico exacto hasta acertar 14) con gráfico SVG.
    - **Estadísticas interactivas** con filtro por período, histograma SVG de sumas vs. media teórica (182,0) y modo oscuro/claro.

## ¿Qué hace esta App?

**Kina** es una aplicación web 100% offline y PWA para consultar el historial oficial de **Kino (Lotería de Concepción, Chile)**, comprobar cartones contra el último sorteo y sus variantes, guardar jugadas personales y explorar la matemática real del azar sin falsas promesas ni "predicciones".

## Stack Técnico

- **Frontend:** HTML5 + CSS3 + Vanilla JS (sin dependencias ni CDNs externos, 100% embebido en `index.html`).
- **PWA:** `manifest.json`, `icon.svg` y Service Worker (`sw.js`) con estrategia *network-first* y fallback offline.
- **Datos y Build:** Python 3 (solo librería estándar): `sync.py`, `build.py` y `analysis.py`.
- **Automatización y Hosting:** GitHub Actions + GitHub Pages (`.github/workflows/sync-and-deploy.yml`).
