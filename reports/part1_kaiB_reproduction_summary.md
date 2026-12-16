# Part 1: KaiB AF-Cluster reproduction summary

## 1. Goal

The goal of Part 1 was to reproduce the main KaiB result from Wayment-Steele et al., *Predicting multiple conformations via sequence clustering and AlphaFold2* (Nature, 2024).

AF-Cluster splits a multiple sequence alignment (MSA) into clusters and runs AlphaFold2 on selected cluster MSAs. The idea is simple: different groups of related sequences may push AlphaFold toward different shapes.

For KaiB, the paper shows:
- Default ColabFold predicts the fold-switched (FS) state.
- Closest-50 (50 closest sequences) predicts the ground state.
- AF-Cluster can recover both states.

We wanted to see if we could reproduce that.

## 2. What we used

- **Input MSA (source of truth):** `third_party/AF_Cluster/data_sep2022/00_KaiB/2QKEE_colabfold.a3m`
- **References:**
  - `2qkeE.pdb` (ground state, chain E)
  - `5jytA.pdb` (fold-switched state, chain A)
- **AF-Cluster code:** original authors' code in `third_party/AF_Cluster/` (used as-is; no algorithm rewrite)
  - Clustering script: `scripts/ClusterMSA.py`
  - Prediction workflow reference: `AF_cluster_in_colabdesign.ipynb`

Bundled KaiB predictions in the upstream repo were used as anchors for comparison, not as our reruns.

## 3. What we ran

### Clustering (local)
We reran `ClusterMSA.py` locally on the KaiB MSA.

- The script’s DBSCAN eps scan samples 25% of sequences without a seed, so the scan is not fully deterministic.
- Our unseeded rerun picked `eps=7.50` and produced 248 clusters.
- A fixed-eps rerun with `--eps_val 7.0` (the value used by the bundled KaiB result) produced 337 clusters vs 329 bundled.
- 315/329 bundled clusters had identical sequence membership.
- Key clusters matched well:
  - Cluster 51: exact match
  - Cluster 150: matched bundled cluster 154 with 269/270 sequence overlap

**What we did with this:** clustering was close but not exactly the same. We used the bundled cluster MSAs as anchors for the AF2 reruns.

### AF2 predictions (Colab T4)
Final prediction reruns were done on Google Colab (T4 free tier) using the original ColabDesign-style AF-Cluster workflow.

**AF-Cluster runs (model_1_ptm, 3 recycles, seed 0):**
- `2QKEE_51` (ground-state target cluster)
- `2QKEE_150` (fold-switched target cluster)
- `2QKEE_U10-097` (control)
- `2QKEE_U10-468` (control)
- `2QKEE_00` (control)
- `smoke_2QKEE_51` (smoke test; same as 51)

**ColabFold baselines (5 models, 3 recycles, alphafold2_ptm, ranked by pLDDT):**
- `2QKEE_default_colabfold` (default/full MSA)
- `2QKEE_closest50` (closest-50 MSA)

An earlier Kaggle attempt had a wrapper bug (the recycle state was reset each recycle), which gave low-confidence AF-Cluster outputs. This was fixed before the final Colab run. Final results use the corrected outputs.

## 4. Results

We compared predictions to both reference structures using CA RMSD and TM-score (residues 1-91). We also checked the C-terminal fold-switch region (residues 51-91).

| Prediction | pLDDT | RMSD to 2QKE (ground) | TM to 2QKE | RMSD to 5JYT (FS) | TM to 5JYT | State |
|---|---:|---:|---:|---:|---:|---|
| AF-Cluster 51 | 0.80 | 1.61 A | 0.920 | 8.16 A | 0.544 | Ground-like |
| AF-Cluster 150 | 0.74 | 7.93 A | 0.551 | 2.02 A | 0.821 | FS-like |
| U10-097 | 0.91 | 8.30 A | 0.470 | 2.41 A | 0.779 | FS-like |
| U10-468 | 0.79 | 1.54 A | 0.917 | 8.16 A | 0.536 | Ground-like |
| Cluster 00 | 0.62 | 3.93 A | 0.656 | 8.42 A | 0.519 | Ground-leaning (weak) |
| Closest-50 (ColabFold) | 85.22 | 1.41 A | 0.925 | 8.19 A | 0.510 | Ground-like |
| Default ColabFold | 87.19 | 8.00 A | 0.503 | 2.23 A | 0.799 | FS-like |

Notes:
- AF-Cluster/ColabDesign pLDDT is saved on a 0-1 scale; ColabFold pLDDT is 0-100.
- How we picked the state: use the higher TM-score. If the difference is very small (< 0.05), call it ambiguous.

## 5. What this shows

This matches the main KaiB claim from the paper:

- **Default ColabFold -> FS-like** (TM 0.799 to 5JYT). Reproduced.
- **Closest-50 -> ground-like** (TM 0.925 to 2QKE). Reproduced.
- **AF-Cluster recovers both states** (cluster 51 ground-like, cluster 150 FS-like). Reproduced.

Controls are consistent: U10-097 is FS-like, U10-468 is ground-like. Cluster 00 is low-confidence and only weakly ground-leaning, so it should not be counted as strong evidence.

## 6. Limits and notes

- **Clustering not fully deterministic:** caused by unseeded eps-scan subsampling in `ClusterMSA.py`. Key clusters still match well (315/329 exact at fixed eps; 51 exact; 150 very close).
- **Not all 329 clusters predicted:** this was a scope choice. We predicted selected clusters/controls needed to test the main claim.
- **Environment/version differences:** ColabFold rerun used versions 1.5.4/1.6.3 (bundled was 1.3.0), but paper target settings were used.
- **A few script bugs were fixed before the final run:** one bug reset the recycle state (bad AF-Cluster outputs), and a few ColabFold wrapper issues were fixed. Final figures/tables use the fixed-run outputs.
- **Metrics:** whole-chain (1-91) and C-terminal region (51-91) TM/RMSD were reported. PAE panels were also generated. This is enough for the Part 1 claim.

## 7. Where the evidence is

- Validation notebook: `notebooks/02_kaiB_result_validation.ipynb`
- Reproduction notebook: `notebooks/01_kaiB_reproduction.ipynb`
- Run manifest: `results/tables/kaiB_run_manifest.csv`
- Validation metrics: `results/tables/kaiB_validation_metrics.csv`, `results/tables/kaiB_validation_metrics_detailed.csv`, `results/tables/kaiB_region_metrics_summary.csv`
- Figures: `results/figures/kaiB/` and `results/figures/kaiB/paper_style/`
- Provenance: `results/provenance/`
- Config/spec: `configs/kaiB_reproduction.yaml`

## 8. Verdict

**Part 1 is done for KaiB.** The main AF-Cluster KaiB result was reproduced.

Next step: Part 2 on other two-state proteins (AF-Cluster vs random subsampling vs BioEmu), using the same manifest/metric setup.
