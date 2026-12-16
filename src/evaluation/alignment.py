"""Alignment and common-residue mapping helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ResidueMapping:
    """Common residues selected for fair structural comparison."""

    model_ids: list
    reference_ids: list
    note: str = ""


def common_residues_by_id(chain_a, chain_b):
    """Return residues with matching Biopython residue IDs present in both chains.

    This is a conservative default; for real KaiB comparisons we may need an
    explicit residue-range/sequence-based mapping documented in the notebook.
    """
    ids_b = {res.id for res in chain_b if "CA" in res}
    common_a = [res for res in chain_a if "CA" in res and res.id in ids_b]
    common_b = [chain_b[res.id] for res in common_a]
    return common_a, common_b


def superimpose_atoms(mobile_atoms, reference_atoms):
    """Superimpose mobile atoms onto reference atoms using Biopython Superimposer.

    Returns (superimposer, rmsd). The superimposer has `rotran` and `transform`.
    """
    from Bio.PDB.Superimposer import Superimposer

    if len(mobile_atoms) != len(reference_atoms):
        raise ValueError(f"Atom count mismatch: {len(mobile_atoms)} != {len(reference_atoms)}")
    if len(mobile_atoms) == 0:
        raise ValueError("No atoms provided for superposition")

    sup = Superimposer()
    sup.set_atoms(reference_atoms, mobile_atoms)
    return sup, float(sup.rms)


def kabsch_rmsd(coords_mobile, coords_reference) -> float:
    """RMSD after optimal superposition for two Nx3 coordinate arrays.

    Uses a lightweight Kabsch implementation to avoid forcing Biopython objects
    in metric-only workflows.
    """
    import numpy as np

    mobile = np.asarray(coords_mobile, dtype=float)
    ref = np.asarray(coords_reference, dtype=float)
    if mobile.shape != ref.shape or mobile.ndim != 2 or mobile.shape[1] != 3:
        raise ValueError(f"Expected matching Nx3 arrays, got {mobile.shape} and {ref.shape}")

    mobile_c = mobile - mobile.mean(axis=0)
    ref_c = ref - ref.mean(axis=0)
    h = mobile_c.T @ ref_c
    u, _, vt = np.linalg.svd(h)
    d = np.linalg.det(vt.T @ u.T)
    rot = vt.T @ np.diag([1.0, 1.0, d]) @ u.T
    mobile_aligned = mobile_c @ rot
    diff = mobile_aligned - ref_c
    return float(np.sqrt((diff * diff).sum() / len(ref)))
