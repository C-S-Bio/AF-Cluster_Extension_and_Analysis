# Third-party work

## AF-Cluster (upstream implementation)

- **Repository:** https://github.com/HWaymentSteele/AF_Cluster
- **Pinned commit:** `6b22451c5a9def576f43824bb5573a9c1faf6c55`
- **Local path:** `third_party/AF_Cluster/` (Git submodule, initialized shallow)
- **License:** MIT, Copyright 2022 H Wayment-Steele. Full text is preserved in `third_party/AF_Cluster/LICENSE`.
- **Paper to cite:** Wayment-Steele, Ojoawo, ... Ovchinnikov, Colwell, Kern (2023), "Predicting multiple conformations via sequence clustering with AlphaFold2", *Nature*. https://www.nature.com/articles/s41586-023-06832-9

### Rules we follow

- Treat the submodule as read-only. Do not edit, reformat or commit changes inside it.
- Record deviations in settings or commands in our own notebooks, not in upstream code.
- If a bug fix is genuinely needed, fork upstream or keep a separately documented patch; do not silently modify the submodule.
- If upstream code or text is copied into this repository's own files, retain the copyright and permission notice from its `LICENSE` in that file or in this document.
- Cite the paper in any report or publication that uses the implementation, its outputs or its data.

## Data and external resources

- The upstream repository ships prediction outputs under `data_sep2022/`. It has a single MIT `LICENSE` at its root and no separate data license, but that does not automatically cover third-party resources the data derives from (experimental/PDB structures, MSAs and sequence databases). Check their terms before redistribution, especially for commercial use.
- Prediction services and model weights used for this project (e.g. AlphaFold2/ColabFold, BioEmu) may carry their own licences, including non-commercial restrictions. Verify them before generating or sharing outputs.
- This repository deliberately gitignores copied structures, MSAs and predictions. Store provenance and locations in the notebooks and `configs/targets.yaml` instead of committing large artefacts.
