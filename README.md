# mcp-astro

Astronomical archive exploration notebooks and utilities powered by the **MANNA** Model Context Protocol (MCP) server (`http://localhost:8000/mcp/`) and **NOIRLab Astro Data Lab**.

## Contents

- `BabySteps.ipynb` — Minimal quickstart connecting `fastmcp.Client` to MANNA (`build_mcp()` / HTTP endpoint).
- `DECaLS_Stamps_DataLab.ipynb` — Queries NOIRLab Astro Data Lab (`ls_dr10` / `ls_dr9`, `decaps_dr2`, `nsc_dr2`) via MANNA MCP tools (`list_archives`, `search_ivoa_registry`, `describe_table`, `run_adql_query`, `search_catalog_by_position`, `search_images_by_position`) for optical catalog sources and FITS image stamps around VVVX galaxy candidates (`nirgc2_gals.csv`), plotting catalog overlays on both FITS cutouts and synthetic WCS sky cutouts.
- `DECaLS_Stamps_LargeStamps_DECaPS.ipynb` — Resumable NOIRLab Data Lab catalog & DECaPS DR2 / DECam FITS stamp workflow for all 2,596 southern Galactic plane VVV galaxies in `large_stamps_decaps.csv`.
- `DELVE_MC_Catalog_DataLab.ipynb` — Extracts Magellanic Clouds **DELVE-MC** (`delve_dr3.mc_object`, `delve_dr3.mc_brick`, `ivoa_delve_dr3.siav1`) catalogs cleanly with brick checkpointing, sentinel cleaning (`99.99`/`999999`), CMD/morphology diagnostics, and optional DELVE/DECam stamp verification.
- `evaluate_stamps_origin.py` — Inspects FITS headers in `stamps_decals/` to report exact counts from **DECaLS**, **DECaPS**, and community CTIO 4m / DECam PI programs alongside Galactic `(l, b)` footprint bounds.
- `decals_catalog_matches.csv` — Optical catalog detections retrieved around target VVVX galaxy positions.

## Environment Setup

Clone `manna` inside this workspace (ignored via `.gitignore`) and sync its virtual environment:

```bash
git clone git@github.com:mardom/manna.git
cd manna && uv sync --group tutorials
```

Start the MANNA MCP HTTP server:

```bash
./manna/.venv/bin/manna
```

Run the FITS stamp survey-origin evaluation:

```bash
./manna/.venv/bin/python evaluate_stamps_origin.py
```
