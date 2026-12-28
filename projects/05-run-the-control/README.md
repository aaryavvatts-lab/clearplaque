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
2. **The original post's control.** Average the distance over every mismatched pair,
   meaning residue *i* with any residue *j* ≠ *i* on the next layer. Then compare that with the
   matched pairs.
3. **Hydrogen-bond register.** Find every backbone hydrogen bond between layers (N to
   O under 3.5 Å, with the C=O pointing at the N), then read off the residue numbers.
   In a parallel, in-register sheet the N of residue *i* bonds to the C=O of residue
   *i − 1* on the next layer, so the shift is 0. It uses different atoms and a different
   rule from the Cα profile, so the two check each other.

## Results

![Offset profiles for all 11 fibrils](../../figures/05-control.png)

- **2BEG, model 1:** mismatched pairs average **17.3 Å**, against 4.66 Å for matched
  pairs, the same as the original post. 99% of hydrogen bonds sit at shift 0.
- **All 11 structures, in every model, are in register.** Every one has its lowest
  point at offset 0, and in every one the hydrogen bonds agree: 88 to 100% of them sit
  at shift 0, so the typical residue sits right on its twin.
- One step out of register already costs 1.2 to 1.3 Å in model 1 of every fibril.

The layers stack the same way everywhere. What changes between the lab and the brain is
how each layer folds, which is Project 4, and what locks it, which is Project 3.

## Run it

```bash
clearplaque run
```

Code: [`src/clearplaque/control.py`](../../src/clearplaque/control.py).
Tests: [`tests/test_control.py`](../../tests/test_control.py).
