#!/usr/bin/env python3
"""Read-only audit helper for KaiB reproduction inputs.

This is a helper invoked from `notebooks/01_kaiB_reproduction.ipynb`; it is not
the experiment record itself. The notebook logs the command and output.

What this script does (small/local only):
- Reads the bundled KaiB MSA, two reference PDBs, KaiB feature JSON zip, and two
  ColabFold result zips from the pinned upstream data bundle.
- Reports MSA header/count/length/hash.
- Reports per-reference chain residue/CA counts and common residue-ID overlap.
- Lists ColabFold zip contents and flags any A3M/MSA-like members (closest-50
  provenance check).
- Ranks bundled AF-Cluster predictions by RMSD to 2QKEE and 5JYTA using
  KaiB_feats.json.zip (evidence for rerun cluster selection).

What this script does NOT do:
- No GPU, no network, no model inference, no clustering, no file writes.
- No AlphaFold/ColabFold/Kaggle/Tamarind jobs.
- Does not modify any repo or upstream files.

Expected runtime: a few seconds on normal hardware.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MSA = ROOT / "third_party/AF_Cluster/data_sep2022/00_KaiB/2QKEE_colabfold.a3m"
DEFAULT_2QKE = ROOT / "third_party/AF_Cluster/data_sep2022/00_KaiB/2qkeE.pdb"
DEFAULT_5JYT = ROOT / "third_party/AF_Cluster/data_sep2022/00_KaiB/5jytA.pdb"
DEFAULT_FEATS = ROOT / "third_party/AF_Cluster/data_sep2022/00_KaiB/KaiB_feats.json.zip"
DEFAULT_DEFAULT_ZIP = ROOT / "third_party/AF_Cluster/data_sep2022/colabfold_outputs/2qke_orig_default_colabfold_jul2022.result.zip"
DEFAULT_TOP50_ZIP = ROOT / "third_party/AF_Cluster/data_sep2022/colabfold_outputs/2qke_top50_seqs_jul2022.result.zip"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_msa(path: Path) -> dict:
    lines = path.read_text(errors="replace").splitlines()
    headers = [line[1:].strip() for line in lines if line.startswith(">")]
    first_seq = []
    saw_header = False
    for line in lines:
        if line.startswith(">"):
            if saw_header:
                break
            saw_header = True
            continue
        if saw_header:
            first_seq.append(line.strip())
    seq = "".join(first_seq)
    ungapped = "".join(c for c in seq if c not in "-.")
    return {
        "path": str(path),
        "sha256": sha256(path),
        "n_records": len(headers),
        "first_header": headers[0] if headers else None,
        "query_len_gapped": len(seq),
        "query_len_ungapped": len(ungapped),
        "query_startswith": ungapped[:20],
        "query_endswith": ungapped[-20:],
    }


def parse_pdb_chain(path: Path, chain_id: str) -> dict:
    residues = {}
    ca_residues = {}
    atom_lines = 0
    for line in path.read_text(errors="replace").splitlines():
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        if len(line) < 26:
            continue
        chain = line[21]
        if chain != chain_id:
            continue
        atom_lines += 1
        atom_name = line[12:16].strip()
        resname = line[17:20].strip()
        resseq = int(line[22:26])
        icode = line[26].strip()
        key = (resseq, icode)
        residues.setdefault(key, resname)
        if atom_name == "CA":
            ca_residues[key] = resname
    keys = sorted(residues)
    ca_keys = sorted(ca_residues)
    return {
        "path": str(path),
        "sha256": sha256(path),
        "chain": chain_id,
        "atom_lines": atom_lines,
        "n_residues": len(keys),
        "n_ca_residues": len(ca_keys),
        "first_residue": keys[0] if keys else None,
        "last_residue": keys[-1] if keys else None,
        "residue_keys": keys,
        "ca_residue_keys": ca_keys,
    }


def compare_refs(ref_a: dict, ref_b: dict) -> dict:
    a = set(ref_a["ca_residue_keys"])
    b = set(ref_b["ca_residue_keys"])
    common = sorted(a & b)
    only_a = sorted(a - b)
    only_b = sorted(b - a)
    return {
        "common_ca_residues": len(common),
        "only_in_a": len(only_a),
        "only_in_b": len(only_b),
        "first_common": common[0] if common else None,
        "last_common": common[-1] if common else None,
        "only_in_a_preview": only_a[:10],
        "only_in_b_preview": only_b[:10],
    }


def inspect_zip(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    a3m = [n for n in names if n.lower().endswith(".a3m")]
    msa_like = [n for n in names if any(x in n.lower() for x in [".a3m", "msa", ".fasta", ".fa"])]
    pdb = [n for n in names if n.lower().endswith(".pdb")]
    return {
        "path": str(path),
        "sha256": sha256(path),
        "n_members": len(names),
        "n_a3m_members": len(a3m),
        "n_pdb_members": len(pdb),
        "a3m_members_preview": a3m[:20],
        "msa_like_preview": msa_like[:20],
        "members_preview": names[:25],
    }


def rank_feats(path: Path, top_n: int = 10) -> dict:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        json_name = next((n for n in names if n.lower().endswith(".json")), names[0])
        with z.open(json_name) as f:
            payload = json.load(f)

    # pandas `.to_json()` dict format: {column: {row_index: value, ...}, ...}
    if isinstance(payload, dict) and payload and all(isinstance(v, dict) for v in payload.values()):
        row_ids = sorted(next(iter(payload.values())).keys(), key=int)
        rows = [
            {column: values.get(i) for column, values in payload.items()}
            for i in row_ids
        ]
    elif isinstance(payload, list):
        rows = payload
    else:
        raise ValueError(f"Unsupported JSON features format: {type(payload)}")

    def name_of(row: dict) -> str:
        p = str(row.get("pdb", row.get("name", "")))
        return Path(p).name

    def pick(row: dict, keys: list[str]) -> dict:
        out = {"name": name_of(row)}
        for k in keys:
            if k in row:
                out[k] = row[k]
        return out

    keys = ["rmsd_ref_2QKEE", "rmsd_ref_5JYTA", "mean_pLDDT", "TMscore_ref_2QKEE", "TMscore_ref_5JYTA"]
    ground = sorted(rows, key=lambda r: (r.get("rmsd_ref_2QKEE", 1e9), -r.get("mean_pLDDT", -1e9)))[:top_n]
    fs = sorted(rows, key=lambda r: (r.get("rmsd_ref_5JYTA", 1e9), -r.get("mean_pLDDT", -1e9)))[:top_n]

    # Also show best "both states recovered?" candidates and controls excluded? No, just evidence.
    ground_non_u = [r for r in ground if "_U" not in name_of(r)]
    fs_non_u = [r for r in fs if "_U" not in name_of(r)]
    return {
        "path": str(path),
        "sha256": sha256(path),
        "json_member": json_name,
        "n_rows": len(rows),
        "available_keys": [k for k in keys if any(k in r for r in rows)],
        "top_ground_like_by_rmsd_2QKEE": [pick(r, keys) for r in ground],
        "top_fs_like_by_rmsd_5JYTA": [pick(r, keys) for r in fs],
        "top_ground_like_non_uniform_preview": [pick(r, keys) for r in ground_non_u[:top_n]],
        "top_fs_like_non_uniform_preview": [pick(r, keys) for r in fs_non_u[:top_n]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only audit of KaiB reproduction inputs.")
    parser.add_argument("--msa", type=Path, default=DEFAULT_MSA)
    parser.add_argument("--ref-2qke", type=Path, default=DEFAULT_2QKE)
    parser.add_argument("--ref-5jyt", type=Path, default=DEFAULT_5JYT)
    parser.add_argument("--feats", type=Path, default=DEFAULT_FEATS)
    parser.add_argument("--default-zip", type=Path, default=DEFAULT_DEFAULT_ZIP)
    parser.add_argument("--top50-zip", type=Path, default=DEFAULT_TOP50_ZIP)
    parser.add_argument("--chain-2qke", default="E")
    parser.add_argument("--chain-5jyt", default="A")
    parser.add_argument("--top-n", type=int, default=10)
    args = parser.parse_args()

    report = {
        "msa": read_msa(args.msa),
        "ref_2qke": parse_pdb_chain(args.ref_2qke, args.chain_2qke),
        "ref_5jyt": parse_pdb_chain(args.ref_5jyt, args.chain_5jyt),
    }
    report["ref_comparison"] = compare_refs(report["ref_2qke"], report["ref_5jyt"])
    report["default_colabfold_zip"] = inspect_zip(args.default_zip)
    report["closest50_colabfold_zip"] = inspect_zip(args.top50_zip)
    report["bundle_features"] = rank_feats(args.feats, top_n=args.top_n)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
