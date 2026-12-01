# AF-Cluster Extension and Analysis

Reproducing results of AF-Cluster, extending its experiments over other targets and methods, and doing a comparative analysis with reliability in mind.

This repository is an **experiment record and analysis layer**. It does not reimplement the authors' pipeline: the original implementation is linked as a Git submodule at `third_party/AF_Cluster/` and is used as-is.

## Scope

1. **Reproduction** — reproduce the KaiB fold-switching result with the authors' implementation.
2. **MSA preparation** — generate and inspect clusters and random-subsampling controls.
3. **Prediction comparison** — document ColabFold, AF-Cluster, random-subsampling and BioEmu runs.
4. **Structural evaluation** — compare predictions against both experimental states (RMSD, TM-score, state-specific metrics).
5. **Results analysis** — aggregate metrics, produce figures and assess reliability.

## Repository layout

```text
configs/                  Experiment metadata (benchmark targets and states)
notebooks/                Numbered notebooks, one per experimental stage
src/evaluation/           Reusable Python helpers (added as notebooks need them)
data/
  references/             Experimental structures for benchmark states
  msas/                   Original and processed MSAs
  metadata/               Chain mappings, state annotations, dataset details
predictions/
  colabfold/              ColabFold outputs
  afcluster/              AF-Cluster outputs
  random_subsampling/     Random MSA subsampling control outputs
  bioemu/                 BioEmu outputs
results/
  tables/                 Aggregated metrics
  figures/                Plots and structural comparisons
third_party/AF_Cluster/   Upstream authors' code (Git submodule, MIT licensed)
```

The notebooks are the backbone of the workflow. `src/evaluation/` is reserved for reusable functionality extracted from them — currently only the package marker exists; modules for structure I/O, alignment and metrics will be added when a notebook needs them.

## Setup

```bash
git clone --recurse-submodules <repository-url>
cd AF-Cluster_Extension_and_Analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If the repository was cloned without submodules:

```bash
git submodule update --init --recursive
```

Upstream scripts used directly from `third_party/AF_Cluster/`:

- `scripts/ClusterMSA.py` — MSA clustering and random subsampling
- `scripts/RunAF2.py` — AlphaFold2 prediction
- `scripts/CalculateModelFeatures.py` — structural comparison to references
- `complete_methods.md` — commands and settings from the paper
- `AFcluster.ipynb`, `AF_cluster_in_colabdesign.ipynb` — original workflows

Do not edit the submodule; record deviations from the authors' settings in the relevant notebook instead.

## Data policy

Large artefacts (reference structures, MSAs and prediction outputs) are excluded by `.gitignore`. Only the directory placeholders (`.gitkeep`), configuration and experiment metadata are tracked. Record where each artefact came from and which settings produced it in the notebook and `configs/targets.yaml`.

## Attribution and third-party code

This project builds on Wayment-Steele, Ojoawo, … Ovchinnikov, Colwell, Kern (2023), "Predicting multiple conformations via sequence clustering with AlphaFold2", *Nature*. https://www.nature.com/articles/s41586-023-06832-9

The authors' implementation is used unmodified as a Git submodule (`third_party/AF_Cluster/`), licensed under MIT (Copyright 2022 H Wayment-Steele). Its license, pinned commit and the rules we follow are documented in [`THIRD_PARTY.md`](THIRD_PARTY.md). Please cite the paper in any report or publication that uses this work.

## Status

Initial scaffolding only. Target entries in `configs/targets.yaml` deliberately use `null` placeholders until the exact experimental structures, chains and constructs have been verified and suitable MSAs located.
