# KaiB reproduction sources (Phase 1 audit)

This file records provenance for the KaiB reproduction. It is a planning/audit artifact; **no prediction reruns, clustering rerun, Kaggle job, or Tamarind job have been executed from this repo**. Only small read-only local audits were run.

## Project context

- Project brief: `extras/ProjectIdeas_CHBI522_All.pdf` (Project 2: Reproducing AF-Cluster and Benchmarking Conformational Ensemble Prediction).
- Local paper copies: `extras/AF-Cluster_s41586-023-06832-9.pdf`, `extras/41467_2024_Article_51801.pdf`, `extras/BioEmu_2024.12.05.626885v2.full.pdf`.

## Upstream (read-only)

- Repo: https://github.com/HWaymentSteele/AF_Cluster
- Pinned submodule commit: `6b22451c5a9def576f43824bb5573a9c1faf6c55`
- License: MIT (Copyright 2022 H Wayment-Steele), `third_party/AF_Cluster/LICENSE`
- Policy: do not modify submodule; record deviations in this repo.

## Canonical paper

- Wayment-Steele HK, Ojoawo A, Otten R, Apitz JM, Pitsawong W, Hömberger M, Ovchinnikov S, Colwell L, Kern D. Predicting multiple conformations via sequence clustering and AlphaFold2. *Nature* (2023). https://doi.org/10.1038/s41586-023-06832-9

## Bundled KaiB anchor artifacts (upstream `data_sep2022/00_KaiB`)

Used as anchors/reference inputs, not as substitutes for our own reruns.

- Input MSA: `third_party/AF_Cluster/data_sep2022/00_KaiB/2QKEE_colabfold.a3m`
- Reference structures: `third_party/AF_Cluster/data_sep2022/00_KaiB/2qkeE.pdb` (chain E; PDB 2QKE), `third_party/AF_Cluster/data_sep2022/00_KaiB/5jytA.pdb` (chain A; PDB 5JYT)
- Clustering log/metadata: `2QKEE.log`, `2QKEE_clustering_assignments.tsv`, `2QKEE_cluster_metadata.tsv`
- Clustered MSAs: `kaib_dbscan_msas/` (1329 A3M files: 329 cluster MSAs + 500 U10 + 500 U100 controls)
- Bundled predictions/features: `preds_3r/`, `KaiB_feats.json.zip`, `msaT_preds/`, `KaiB_landscape_figures.ipynb`
- ColabFold result zips: `data_sep2022/colabfold_outputs/2qke_orig_default_colabfold_jul2022.result.zip`, `data_sep2022/colabfold_outputs/2qke_top50_seqs_jul2022.result.zip`

## Original clustering anchor (from `2QKEE.log`)

- Gap cutoff 25%: 1021 sequences removed, 7137 remaining
- DBSCAN scan selected `eps=7.00` (min_samples default 3 in script)
- 329 clusters, 2628/7137 not clustered (0.37)
- Avg identity to query: unclustered 0.39, clustered 0.43

## Phase 1 read-only audit (completed)

Audit script: `scripts/audit_kaiB_inputs.py` (pure Python stdlib; CPU-only, no writes except manual redirect/extraction; no model inference).

### Input MSA

- SHA256: `1b82de95761fdeb77c42e828230c850201ecccb0dd4f194f9726c3fc93540536`
- 8159 records; first header `101`; query length 91 (ungapped)
- Query starts `RKTYVLKLYVAGNTPNSVRA...`; ends `...IIGDLSNREKVLIGLDLLYE`

### Reference structures / comparison mask

- `2qkeE.pdb` chain E: SHA256 `d02489398944efa20a2039f2e6ee0d0e3a96e75d7ed3a3dad78d21bae6bd1194`; 91 residues, 91 CA atoms, residue keys 1–91.
- `5jytA.pdb` chain A: SHA256 `186305457d6c19f7583c0a7d75dc4b90c961b62b80f4e0fafb75c9f447079ed5`; 91 residues, 91 CA atoms, residue keys 1–91.
- Common CA-residue IDs: 91/91 (1–91); no residue-ID exclusions needed for a simple first-pass mask.

### State mapping (confirmed)

Paper Fig. 1 caption explicitly maps:

- Ground state = PDB **2QKE** (`2qkeE.pdb`, chain E)
- FS / fold-switched state = PDB **5JYT** (`5jytA.pdb`, chain A)

Bundle notebook convention (`KaiB_landscape_figures.ipynb`):

- `rmsd_ref_2QKEE < 0.3` labeled Ground state
- `rmsd_ref_5JYTA < 0.3` labeled FS state

Paper also notes the first 50 residues are identical in both states (Fig. 1a–c); region-specific metrics should account for this.

### Closest-50 provenance (confirmed)

- Bundle zip: `2qke_top50_seqs_jul2022.result.zip`
- A3M member: `2qke_top50_seqs_3b8b0.custom.a3m`
- A3M SHA256: `d2f64dbe87139560157ebf1853909a6f72beb2d0a6fbfc31ee4faf0426503e4b`
- Local extracted copy (gitignored): `data/msas/kaiB/2QKEE_closest50_author_anchor.a3m`
- Derivation rule: bundled custom A3M is **query + first 49 non-query records in the supplied `2QKEE_colabfold.a3m` order** (ColabFold ranking). All 50 records match supplied MSA records 0–49 exactly by header and sequence. It is **not** the same as re-ranking all MSA sequences by simple pairwise identity.

### ColabFold zip settings / discrepancy

Both bundled ColabFold zips contain 5 PDBs and their score JSONs, and `config.json` records ColabFold 1.3.0, commit `26de12d3afb5f85d49d0c7db1b9371f034388395`, `AlphaFold2-ptm`, 5 models, `rank_by=pLDDT`.

- Default zip: `test_7eb38.a3m` has 7994 records.
- Both zips' `config.json` record `num_recycles=1`, while `complete_methods.md` says **3 recycles** for Fig. 1 KaiB ColabFold results. Record this discrepancy; keep paper setting (3) as our rerun target unless a platform adaptation forces otherwise.

## Clustering rerun attempt log

- **Attempt 1 (2026-12-15):** upstream `ClusterMSA.py` failed immediately with `ModuleNotFoundError: No module named 'Bio'`; kernel lacked `biopython` and `polyleven`. Empty output directory and raw failure log archived at `results/tables/kaiB_clustering_rerun_attempt1_fail.log`. No clustering result was produced.
- Fix: install `biopython` and `polyleven` in the run kernel, then rerun the clustering cell. `polyleven>=0.8` added to `requirements.txt`.
- The notebook now includes a dependency-check cell and a guarded comparison cell so a failed rerun is reported clearly instead of producing misleading `None` values.
- **Attempt 2 (2026-12-15, unseeded scan):** completed in 8.4 s. Selected `eps=7.50`, 248 clusters, 1,756/7,137 unclustered. Bundle selected `eps=7.00`. Cause: upstream `ClusterMSA.py` chooses `eps` from an unseeded `df.sample(frac=0.25)`.
- **Attempt 3 (2026-12-15, fixed eps):** used `--eps_val 7.0 --n_controls 0` to test the deterministic full-data clustering. Got 337 clusters and 2,657/7,137 unclustered vs bundled 329 and 2,628. 315/329 bundled clusters had exactly the same membership. Key clusters: 51 maps exactly; 150 maps to rerun label 154 with 269/270 shared sequences; 286 maps to label 294 exactly. Only 14/329 cluster MSAs differed after best-overlap label mapping.
- Environment for attempts 2/3: Python 3.12.7, NumPy 2.4.3, pandas 3.0.1, scikit-learn 1.8.0, Biopython 1.88, polyleven 0.12.0. A small out-of-notebook probe with scikit-learn 1.2.2 and 1.3.2 also produced 337 clusters, so the remaining deviation is not solely a recent scikit-learn change.
- Verdict: **partial clustering reproduction**. Use bundled cluster MSAs as anchors for state selection; do not claim bit-exact clustering reproduction.

## Kaggle rerun notebook preparation

- `notebooks/kaggle/01_kaiB_afcluster_kaggle_rerun.ipynb` is now adapted from the pinned upstream ColabDesign notebook, not just a template.
- Input A3Ms must be staged in a Kaggle dataset (e.g. `/kaggle/input/kaib-msas`) matching the paths and SHA256 hashes recorded in the notebook.
- No Colab-only imports/mounting; query sequence is read from the staged A3M and checked as 91 aa.
- AF-Cluster uses ColabDesign at pinned gamma commit `3bfd1566631eb1c95536c4c7cc985b399e09853a`, model 1, 3 recycles, no early stopping/dropout/mlm; r0–r3 are saved and r3 is the paper-style final model.
- ColabFold controls use CLI v1.5.4, 5 models, 3 recycles, `alphafold2_ptm`, rank by pLDDT. Bundled anchors used ColabFold 1.3.0 and `num_recycles=1` in config; discrepancy stays recorded.
- Notebook writes manifest/runlog/environment JSON on Kaggle and packages small logs plus prediction outputs into `kaiB_rerun_outputs.zip` for export.
- **Not executed yet.** First compute step remains the one-prediction smoke test, to be run by the user.

## Final evidence-based rerun selection (before any AF2 reruns)

From `KaiB_feats.json.zip` / `KaiB_landscape_figures.ipynb` / cluster metadata:

- Ground-like rerun: **2QKEE_51** (cluster size 4; bundled RMSD to 2QKE 0.1616; pLDDT 79.95; in Fig. 1e-style top-5 ground reps by pLDDT).
- FS-like rerun: **2QKEE_150** (cluster size 271; bundled RMSD to 5JYT 0.1724; pLDDT 90.37; highest-pLDDT FS tree cluster).
- Controls:
  - **2QKEE_U10-097** (U10 FS-like; pLDDT 91.62; highest-pLDDT U10 control).
  - **2QKEE_U10-468** (only U10 ground-like control; pLDDT 65.05; tests low-confidence rare uniform ground state).
  - **2QKEE_00** (first cluster / methods example; size 118; bundled prediction intermediate and low confidence).
- Optional fourth control if compute allows: **2QKEE_286** (highest-pLDDT "Other" tree cluster, not assigned to either state).

All selected MSA files were confirmed present in `kaib_dbscan_msas/`.

## Known upstream doc/path mismatches (do not copy blindly)

- `complete_methods.md` uses `run_af2.py` but actual script is `scripts/RunAF2.py`.
- `complete_methods.md` shows duplicated `AF_Cluster/data_sep2022/AF_Cluster/data_sep2022/...` path and `msas/`; actual path is `data_sep2022/00_KaiB/kaib_dbscan_msas/2QKEE_00.a3m`.
- `RunAF2.py` assumes local AlphaFold 2.2 + params/JAX (`--af2_dir` default points to author machine path); not the default execution route.
- `AFcluster.ipynb` and `AF_cluster_in_colabdesign.ipynb` are Colab-oriented; Kaggle adaptation required (paths/deps/params/output export).

## Execution plan (approved direction)

- Primary AF2 reruns: Kaggle T4 GPU, authors' AF-Cluster notebook adapted for Kaggle.
- Fallback for compute bottlenecks/unavailable Kaggle: Tamarind Bio or other hosted prediction server (record settings/provenance; supplementary when not paper-identical).
- Local: audit/spec, clustering rerun+diff, evaluation/plots/metrics, manifests.
- No heavy scripts, predictions, clustering rerun, or background jobs without explicit approval.
