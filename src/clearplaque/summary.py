"""Pull the five projects together into one lab-versus-brain comparison."""

from __future__ import annotations

from statistics import median

from clearplaque.panel import ANCHOR, BY_ID, GROUP_LABELS


def _between_layer_clasp(clasp: dict) -> tuple[float | None, int | None]:
    """Share of layer pairs held by D23-K28, at the layer distance where it is most common."""
    dk = clasp.get("d23_k28")
    if not dk:
        return None, None
    b = dk["between_layers"]
    return b["best_share"], b["best_step"]


def _within_clasp(clasp: dict) -> float | None:
    dk = clasp.get("d23_k28")
    return dk["share_under_cutoff"]["same_molecule"] if dk else None


def _sim(similarity: dict, a: str, b: str) -> dict:
    return similarity["pairs"].get(f"{a}|{b}") or similarity["pairs"][f"{b}|{a}"]


def row(pdb_id: str, r: dict, similarity: dict) -> dict:
    e = BY_ID[pdb_id]
    meta, meet, lad, cl, sh, co = (
        r[k] for k in ("metadata", "meet", "ladder", "clasp", "shape", "control")
    )
    others = [o for o in similarity["ids"] if o != pdb_id]
    nearest = min(others, key=lambda o: _sim(similarity, pdb_id, o)["rmsd"])
    top = cl["bridge_types"][0] if cl["bridge_types"] else None
    clasp_share, clasp_step = _between_layer_clasp(cl)
    return {
        "pdb_id": pdb_id,
        "nickname": e.nickname,
        "group": e.group,
        "group_label": e.group_label,
        "peptide": e.peptide,
        "method": meta["method"],
        "resolution": meta["resolution_angstrom"],
        "year": meta["citation"]["year"],
        "molecules": meet["molecules"],
        "protofilaments": meet["protofilaments"],
        "first_residue": meet["first_residue"],
        "last_residue": meet["last_residue"],
        "modelled_fraction": meet["modelled_fraction"],
        "well_defined_first": meet["well_defined_first"],
        "well_defined_last": meet["well_defined_last"],
        "spacing_median": lad["ensemble"]["pooled"]["median"],
        "in_ladder_fraction": lad["ensemble"]["pooled_in_ladder_fraction"],
        "hbond_median": lad["model_1"]["hbond_median"],
        "rise": lad["ensemble"]["rise_mean_of_model_means"],
        "beta_box_fraction": sh["beta_box_fraction"],
        "dssp_strand_fraction": sh["dssp_strand_fraction"],
        "bridges_per_model": sum(cl["per_model_by_relation"].values()),
        "top_bridge": None if top is None else f"{top['kind']} ({top['relation']})",
        "d23_k28_between_layers": clasp_share,
        "d23_k28_layers_apart": clasp_step,
        "d23_k28_same_molecule": _within_clasp(cl),
        "in_register": co["verdict"] == "in register",
        "hbond_share_in_register": co["hbond_share_in_register"]["mean"],
        "mismatched_mean": co["model_1"]["mismatched"]["mismatched_mean"],
        "nearest_fold": nearest,
        "nearest_fold_rmsd": _sim(similarity, pdb_id, nearest)["rmsd"],
        "rmsd_to_anchor": None if pdb_id == ANCHOR else _sim(similarity, pdb_id, ANCHOR)["rmsd"],
    }


def summarise(results: dict[str, dict], similarity: dict) -> dict:
    rows = [row(i, r, similarity) for i, r in results.items()]
    brain_ids = [r["pdb_id"] for r in rows if r["group"] == "brain"]
    lab_ids = [r["pdb_id"] for r in rows if r["group"] == "lab"]
    anchor_to_brain = {b: _sim(similarity, ANCHOR, b)["rmsd"] for b in brain_ids}
    best_lab_for_brain = {
        b: min(((lab, _sim(similarity, lab, b)["rmsd"]) for lab in lab_ids), key=lambda t: t[1])
        for b in brain_ids
    }
    spacing = [r["spacing_median"] for r in rows]
    return {
        "groups": GROUP_LABELS,
        "anchor": ANCHOR,
        "rows": rows,
        "headline": {
            "structures": len(rows),
            "all_in_register": all(r["in_register"] for r in rows),
            "spacing_median_range": [min(spacing), max(spacing)],
            "spacing_median_of_medians": median(spacing),
            "anchor_rmsd_to_brain": anchor_to_brain,
            "closest_lab_fold_to_brain": {
                b: {"pdb_id": p, "rmsd": d} for b, (p, d) in best_lab_for_brain.items()
            },
            "between_layer_d23_k28": {
                r["pdb_id"]: {
                    "share": r["d23_k28_between_layers"],
                    "layers_apart": r["d23_k28_layers_apart"],
                }
                for r in rows
            },
        },
    }
