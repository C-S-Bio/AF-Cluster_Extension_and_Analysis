"""Metrics for structural comparison.

TM-score support is optional at import time so local validation can still run
before `tmtools` is installed. Pin/install `tmtools` when running TM-score.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np


def rmsd(coords_a: Sequence[Sequence[float]], coords_b: Sequence[Sequence[float]]) -> float:
    """Unaligned RMSD between two same-shaped coordinate sets."""
    a = np.asarray(coords_a, dtype=float)
    b = np.asarray(coords_b, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"Coordinate shape mismatch: {a.shape} != {b.shape}")
    diff = a - b
    return float(np.sqrt((diff * diff).sum() / len(a)))


def tm_score(coords_mobile: Sequence[Sequence[float]], coords_reference: Sequence[Sequence[float]]):
    """Compute TM-score using tmtools.

    Returns the tmtools result object (contains tm_norm_chain1/2, rmsd, etc.).
    Install with `pip install tmtools` (pin version in requirements when confirmed).
    """
    try:
        from tmtools import tm_align
    except Exception as e:  # pragma: no cover - dependency may be absent locally
        raise ImportError(
            "tmtools is required for TM-score. Install/pin it before running TM-score metrics."
        ) from e

    mobile = np.asarray(coords_mobile, dtype=float)
    ref = np.asarray(coords_reference, dtype=float)
    if mobile.ndim != 2 or ref.ndim != 2 or mobile.shape[1] != 3 or ref.shape[1] != 3:
        raise ValueError("TM-score expects Nx3 coordinate arrays")
    # tmtools API expects (coords1, coords2, seq1, seq2); use placeholder seqs.
    seq1 = "A" * len(mobile)
    seq2 = "A" * len(ref)
    return tm_align(mobile, ref, seq1, seq2)


def mean_plddt_from_pdb_bfactor(structure, chain_id: str | None = None) -> float:
    """Approximate mean pLDDT from AlphaFold PDB B-factor/CA atoms."""
    values = []
    for model in structure:
        chains = [model[chain_id]] if chain_id else list(model)
        for chain in chains:
            for residue in chain:
                if "CA" in residue:
                    values.append(float(residue["CA"].bfactor))
        break
    if not values:
        raise ValueError("No CA B-factors found for pLDDT summary")
    return float(np.mean(values))


def summarize_pairwise_scores(records):
    """Small helper to convert score dict records to a pandas DataFrame."""
    import pandas as pd

    return pd.DataFrame.from_records(records)
