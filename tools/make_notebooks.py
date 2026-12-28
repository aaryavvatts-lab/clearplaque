"""Build the five project notebooks (run from the repo root)."""

from pathlib import Path

import nbformat as nbf

SETUP = """import os, sys, pathlib

if "google.colab" in sys.modules:  # running in Google Colab
    !git clone -q https://github.com/aaryavvatts-lab/clearplaque.git
    %cd clearplaque
    !pip install -q gemmi pydssp
else:  # running from projects/<project>/ in a local copy
    os.chdir(pathlib.Path.cwd().parents[1])
sys.path.insert(0, "src")

from clearplaque.fetch import fetch
from clearplaque.panel import PANEL
from clearplaque.structure import load_fibril

fetch()  # downloads the 11 structures from the RCSB PDB (skips any already here)
fibrils = {e.pdb_id: load_fibril(f"data/structures/{e.pdb_id}.cif", e.pdb_id) for e in PANEL}
print("loaded:", ", ".join(fibrils))"""

PROJECTS = {
    "01-meet-the-fibril": (
        "Project 1: Meet the fibril",
        "What is inside each structure file: molecules, stacks, residues in the model, sequence.",
        [
            """from clearplaque.meet import meet

rows = {e.pdb_id: meet(fibrils[e.pdb_id], e) for e in PANEL}
b = rows["2BEG"]
print(f"molecules: {b['molecules']} | residues in each: {b['residues_per_molecule']} | "
      f"numbered {b['first_residue']}-{b['last_residue']}")
print(f"sequence: {b['sequence']} | hydrophobic: {b['hydrophobic']} of {len(b['sequence'])}")""",
            """import pandas as pd

pd.DataFrame([{
    "PDB": e.pdb_id, "source": e.group_label, "peptide": e.peptide,
    "molecules": rows[e.pdb_id]["molecules"],
    "stacks": rows[e.pdb_id]["protofilaments"],
    "residues in the model": f"{rows[e.pdb_id]['first_residue']}-{rows[e.pdb_id]['last_residue']}",
    "hydrophobic": f"{rows[e.pdb_id]['hydrophobic']}/{rows[e.pdb_id]['residues_per_molecule']}",
} for e in PANEL])""",
        ],
    ),
    "02-measure-the-ladder": (
        "Project 2: Measure the ladder",
        "How far apart the layers sit, measured three ways and across every model.",
        [
            """from clearplaque.ladder import ladder

lad = {i: ladder(f) for i, f in fibrils.items()}
m1 = lad["2BEG"]["model_1"]
print(f"2BEG model 1 stacking distance: {m1['mean']:.2f} ± {m1['sd']:.2f} Å")
print(f"hydrogen bonds: median {m1['hbond_median']:.2f} Å | rise along the axis: {m1['rise_mean']:.2f} Å")""",
            """import matplotlib.pyplot as plt

prof = lad["2BEG"]["profile"]
plt.figure(figsize=(7, 3))
plt.axhspan(4.7, 4.9, color="#e7e7e7")
plt.plot(list(prof), list(prof.values()), "o-", color="#257de0")
plt.xlabel("residue"); plt.ylabel("spacing to the layer above (Å)")
plt.title("2BEG, model 1", loc="left"); plt.show()""",
            """import pandas as pd

pd.DataFrame([{
    "PDB": i, "models": r["ensemble"]["models"],
    "median spacing (Å)": round(r["ensemble"]["pooled"]["median"], 2),
    "in the ladder": f"{r['ensemble']['pooled_in_ladder_fraction']:.0%}",
    "H-bond median (Å)": round(r["model_1"]["hbond_median"], 2),
} for i, r in lad.items()])""",
        ],
    ),
    "03-find-the-clasp": (
        "Project 3: Find the clasp",
        "Every salt bridge in every fibril, and which ones use the D23–K28 clasp.",
        [
            """from clearplaque.clasp import d23_k28

dk = d23_k28(fibrils["2BEG"].first)
print("D23-K28 same molecule:", [round(x, 1) for x in dk["same_molecule"]])
print("D23-K28 next molecule:", [round(x, 1) for x in dk["d23_below_k28_above"]])""",
            """import pandas as pd
from clearplaque.clasp import clasp

out = []
for e in PANEL:
    c = clasp(fibrils[e.pdb_id], e)
    top = c["bridge_types"][0] if c["bridge_types"] else None
    share = c["d23_k28"]["share_under_cutoff"] if c["d23_k28"] else {}
    out.append({"PDB": e.pdb_id, "source": e.group_label,
                "most common bridge": f"{top['kind']} ({top['relation']})" if top else "none",
                "D23-K28 between layers": max(share.get("d23_below_k28_above") or 0,
                                              share.get("d23_above_k28_below") or 0)})
pd.DataFrame(out)""",
        ],
    ),
    "04-check-the-shape": (
        "Project 4: Check the shape",
        "Backbone angles, DSSP, and how each fold compares with the others.",
        [
            """from clearplaque.shape import shape

sh = shape(fibrils["2BEG"])
print(f"residues in the beta region: {sh['middle_chain_beta']} of {sh['middle_chain_angles']}")
print(f"all models: beta region {sh['beta_box_fraction']:.0%}, DSSP strand {sh['dssp_strand_fraction']:.0%}")""",
            """import matplotlib.pyplot as plt

fig, axes = plt.subplots(3, 4, figsize=(11, 8))
for ax, e in zip(axes.flat, PANEL):
    for layer in shape(fibrils[e.pdb_id])["cross_section"]:
        xs, ys = zip(*layer["xy"])
        ax.plot(xs, ys, lw=2)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(e.pdb_id)
axes.flat[-1].axis("off"); plt.show()""",
            """import pandas as pd
from clearplaque.shape import fold_similarity

ids = [e.pdb_id for e in PANEL]
rmsd = pd.DataFrame(index=ids, columns=ids, dtype=float)
for a in ids:
    for b in ids:
        rmsd.loc[a, b] = 0.0 if a == b else fold_similarity(fibrils[a].first, fibrils[b].first)["rmsd"]
rmsd.round(1)""",
        ],
    ),
    "05-run-the-control": (
        "Project 5: Run the control",
        "Is the stacking in register? Offset profile, mismatched pairs and hydrogen-bond register.",
        [
            """from clearplaque.control import control

ctl = {i: control(f) for i, f in fibrils.items()}
mm = ctl["2BEG"]["model_1"]["mismatched"]
print(f"mismatched pairs: mean {mm['mismatched_mean']:.1f} Å (matched {mm['matched_mean']:.2f} Å)")""",
            """import matplotlib.pyplot as plt

plt.figure(figsize=(7, 4))
for i, r in ctl.items():
    p = r["model_1"]["profile"]
    ks = sorted(int(k) for k in p)
    plt.plot(ks, [p[str(k)]["median"] for k in ks], lw=2.5 if i == "2BEG" else 1, label=i)
plt.xlabel("offset"); plt.ylabel("median Cα distance (Å)"); plt.legend(ncol=2, fontsize=8)
plt.show()""",
            """import pandas as pd

pd.DataFrame([{"PDB": i, "models in register": f"{r['models_in_register']}/{r['models']}",
               "H-bonds at shift 0": f"{r['hbond_share_in_register']['mean']:.0%}"}
              for i, r in ctl.items()])""",
        ],
    ),
}

for folder, (title, blurb, cells) in PROJECTS.items():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python",
    }
    nb.cells = [
        nbf.v4.new_markdown_cell(
            f"# {title}\n\n{blurb}\n\nRun the cells in order. The first "
            "one sets everything up and downloads the structures."
        ),
        nbf.v4.new_code_cell(SETUP),
        *[nbf.v4.new_code_cell(c) for c in cells],
    ]
    nbf.write(nb, Path("projects") / folder / "notebook.ipynb")
    print("wrote", folder)
