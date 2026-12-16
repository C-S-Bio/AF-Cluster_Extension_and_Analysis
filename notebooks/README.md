# Notebook rules for reproduction runs

Notebooks are the **authoritative experiment records** for this project. All actual reproduction work should be launched, observed, and summarized from a notebook so that inputs, commands, outputs, deviations, and decisions are visible in one place later.

## Simple rules

1. **Notebook-first execution**
   - Local reproduction work (input audit, clustering rerun, comparisons, evaluation) belongs in `notebooks/01_kaiB_reproduction.ipynb` / `notebooks/02_kaiB_result_validation.ipynb`.
   - GPU AF2 reruns belong in `notebooks/kaggle/01_kaiB_afcluster_kaggle_rerun.ipynb` (or a clearly named hosted-server equivalent).
   - Do not run unlogged standalone jobs that produce reproduction evidence.

2. **Scripts are helpers, not records**
   - `scripts/audit_kaiB_inputs.py` is a small helper invoked from the notebook; its run/output is recorded in the notebook and in `data/metadata/kaiB_sources.md`.
   - Reusable parsing/metrics code lives in `src/evaluation/` and is called from notebooks.
   - Upstream scripts under `third_party/AF_Cluster/` stay read-only and are invoked from a notebook with explicit output paths.

3. **Permission-gated cells**
   - Cells that run clustering, AF2, ColabFold, or any hosted/GPU work are marked `# APPROVAL REQUIRED`.
   - Do not execute those cells without explicit user approval.

4. **Run log**
   - Each notebook has a run-log/markdown section. Record date, command/cell, environment, output paths, hashes, and result.
   - Small manifests/tables are saved under `results/tables/`; large MSAs/predictions stay outside Git.

5. **Anchors vs reruns**
   - Bundled upstream predictions are anchors only.
   - Every result table must distinguish our reruns from bundled anchors.
