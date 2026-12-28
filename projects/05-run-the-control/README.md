# Project 5: Run the control

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/05-run-the-control/notebook.ipynb)

**Question:** is the 4.7 Å spacing real, or would any two residues sit that close?

A measurement means little without a control. If the molecules are stacked **in
register**, each residue sits right on top of the same residue in the next layer. That
should make matched pairs close and every other pairing far. This project tests it three
ways.

## What it does

1. **Offset profile.** Pair residue *i* on one layer with residue *i + offset* on the
   next, for offsets −6 to +6, and take the median distance. In register means the
   lowest point sits at offset 0.
2. **The original post's control.** Average the distance over every mismatched pair
   (residue *i* with any residue *j* ≠ *i* on the next layer). Then compare that with the
   matched pairs.
3. **Hydrogen-bond register.** Read the residue numbers off every backbone hydrogen bond
   between layers. In a parallel, in-register sheet the N of residue *i* bonds to the
   C=O of residue *i − 1* on the next layer, so the shift is 0. This uses no distances
   at all, so it is a fully independent check.

## Results

![Offset profiles for all 11 fibrils](../../figures/05-control.png)

- **2BEG, model 1:** mismatched pairs average **17.3 Å**, against 4.66 Å for matched
  pairs, the same as the original post. 99% of hydrogen bonds sit at shift 0.
- **All 11 structures, in every model, are in register.** Every one has its lowest
  point at offset 0, and in every one the hydrogen bonds agree.
- One step out of register already costs 1.1 to 1.5 Å in every fibril.

The layers stack the same way everywhere. What changes between the lab and the brain is
how each layer folds (Project 4) and what locks it (Project 3).

## Run it

```bash
clearplaque run
```

Code: [`src/clearplaque/control.py`](../../src/clearplaque/control.py).
Tests: [`tests/test_control.py`](../../tests/test_control.py).
