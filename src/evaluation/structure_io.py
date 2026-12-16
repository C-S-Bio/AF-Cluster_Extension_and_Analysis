"""Structure loading/selection helpers.

These helpers are intentionally minimal; extend them when the validation notebook
needs specific residue-mapping or PAE/parsing behavior.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable


def load_structure(path: str | Path):
    """Load a PDB/mmCIF structure with Biopython.

    Returns a Bio.PDB.Structure.Structure.
    """
    from Bio.PDB import MMCIFParser, PDBParser

    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in {".cif", ".mmcif"}:
        parser = MMCIFParser(QUIET=True)
    else:
        parser = PDBParser(QUIET=True)
    return parser.get_structure(path.stem, str(path))


def get_model(structure, model_id: int = 0):
    """Return a model from a Biopython structure."""
    return structure[model_id]


def get_chain(structure, chain_id: str, model_id: int = 0):
    """Return a chain from a structure by chain ID."""
    return get_model(structure, model_id=model_id)[chain_id]


def iter_residues(chain, include_hetatm: bool = False):
    """Iterate residues in a chain, optionally excluding HETATM/waters."""
    for residue in chain:
        hetflag, _, _ = residue.id
        if include_hetatm or hetflag == " ":
            yield residue


def residue_key(residue):
    """Stable residue key for mapping/comparison (hetflag, resseq, icode)."""
    return residue.id


def residue_sequence(chain, include_hetatm: bool = False) -> str:
    """Return one-letter amino-acid sequence for standard residues in a chain."""
    from Bio.PDB.Polypeptide import is_aa, protein_letters_3to1

    seq = []
    for residue in iter_residues(chain, include_hetatm=include_hetatm):
        if not is_aa(residue, standard=False):
            continue
        resname = residue.get_resname().upper()
        if resname in protein_letters_3to1:
            seq.append(protein_letters_3to1[resname])
        else:
            seq.append("X")
    return "".join(seq)


def select_ca_atoms(residues: Iterable):
    """Return CA atoms for residues that contain a CA atom."""
    atoms = []
    for residue in residues:
        if "CA" in residue:
            atoms.append(residue["CA"])
    return atoms
