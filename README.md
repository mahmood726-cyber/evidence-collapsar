# The Evidence Collapsar

Evidence Collapsar is a simulated browser-first dashboard and Python pipeline for shrinking classical hazard-ratio estimates with a bias-aware, quantum-style evidence model.

The current repo is intentionally small and deterministic. It uses five simulated review bundles, writes a repo-local JSON artifact, and renders that artifact in the dashboard. This is an exploratory methods demo, not a clinically validated estimator.

## Features
- **Bias-aware density matrices:** Trial states depend on effect size, precision, and prior bias probability.
- **Deterministic collapse factor:** Classical pooled hazard ratios are shrunk toward the null with a bounded factor derived from validity and entropy.
- **Browser dashboard:** The UI loads the exported JSON, shows visible status/error states, and renders review-level summaries.
- **Offline-first front end:** The browser UI uses local assets only and no third-party CDN.

## Project Structure
- `core/math.py`: density-matrix construction and entropy/collapse utilities
- `core/pipeline.py`: simulated review pipeline and JSON export
- `data/collapsar_results.js`: inline browser bundle for `file://` and static hosting
- `data/collapsar_results.json`: canonical dashboard payload
- `index.html`: dashboard shell
- `app.js`: charting and DOM rendering
- `tests/`: regression coverage for the model and pipeline

## Run

```bash
python3 core/pipeline.py
python3 -m http.server 8765
```

Then open `http://127.0.0.1:8765`. The page also has a repo-local JS data bundle, so it can still render if JSON fetch is unavailable.

## Validate

```bash
pytest -q
node --check app.js
```
