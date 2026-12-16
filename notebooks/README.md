# Notebook rules

These notebooks are where we keep the actual experiment records. If we run something important, it should show up in a notebook so we can see what was run, what came out, and any issues.

## Simple rules

1. **Do the real work from notebooks**
   - Local work (input checks, clustering rerun, evaluation) goes in `notebooks/01_kaiB_reproduction.ipynb` or `notebooks/02_kaiB_result_validation.ipynb`.
   - GPU/AF2 runs go in `notebooks/kaggle/01_kaiB_afcluster_kaggle_rerun.ipynb` or `notebooks/colab/01_kaiB_afcluster_colab_rerun.ipynb`.
   - Don’t run important experiments only in a loose terminal command with no record.

2. **Scripts are helpers**
   - Small helper scripts (like `scripts/audit_kaiB_inputs.py`) are fine, but the run and result should still be recorded in the notebook.
   - Reusable code goes in `src/evaluation/` and gets called from notebooks.
   - Scripts in `third_party/AF_Cluster/` are read-only. Run them as-is and save outputs to our own folders.

3. **Ask before heavy runs**
   - Cells that run clustering, AF2, ColabFold, or GPU/hosted jobs are marked `# APPROVAL REQUIRED`.
   - Don’t run those without asking first.

4. **Write down what happened**
   - Add the date, command/cell, environment, output path, and result.
   - Save small tables/manifests in `results/tables/`. Keep big MSAs/predictions outside Git.

5. **Keep reruns and bundled files separate**
   - Bundled upstream predictions are reference/anchor files, not our reruns.
   - Tables should make it clear which rows are reruns and which are bundled anchors.
