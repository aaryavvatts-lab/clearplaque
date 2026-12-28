# Project 4: Check the shape

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/04-check-the-shape/notebook.ipynb)

**Question:** how does each layer fold, and do the folds match?

Each molecule in a fibril lies flat, as a zig-zag β-strand that bends back on itself.
This project checks that the backbone really is β-strand, then lays the folds side by
side and measures how alike they are.

## What it does

1. **Backbone angles.** Every residue has two backbone angles, φ and ψ. Residues with
   φ between −180° and −45° and ψ above 90° (or below −150°) sit in the β region.
2. **A second opinion.** DSSP, the standard way to assign secondary structure from
   hydrogen-bond energies, run with pydssp on every model.
3. **The fold itself.** One layer from each fibril, viewed straight down the long axis.
4. **How alike are two folds?** Two measures, both over the residues the two structures
   share: which residue pairs touch (any heavy atoms within 4.5 Å, counting the
   neighbouring layers too, since many folds are staggered), and the RMSD of the Cα and
   Cβ atoms of two stacked layers after the best overlay. Two layers and the Cβ atoms
   make the fold three-dimensional, so a fold can never match its own mirror image.
5. **Drawn the same way round.** A fibril looks mirrored from its other end, so each
   drawing is viewed from the end that best matches its closest relative, starting
   from 2BEG.

## Results

![Each fibril seen down its long axis](../../figures/04-shape.png)

![2BEG backbone angles](../../figures/04-ramachandran.png)

- **2BEG:** 19 of 24 residues in the middle molecule sit in the β region, as in the
  original post. Across all 10 models, 80% of residues do, and DSSP gives 84% on the
  same residues.
- **2BEG is a U.** Two strands joined by a turn.
- **The patient-brain Aβ42 folds (7Q4B and 7Q4M) are S-shaped.** Their nearest lab
  matches are the newer S-shaped lab fibrils: 7Q4M sits 3.7 Å from 5OQV, and 7Q4B sits
  4.7 Å from both 2MXU and 5KK3. By shared contacts, each one's closest lab match is
  5OQV. Both sit **more than 11 Å from 2BEG**.
- 6SHS, the Aβ40 fibril from brain tissue, has a fold unlike any lab structure here:
  its closest lab structure, 2BEG, is 14 Å away, and it shares almost no contacts with
  any of them.

## Run it

```bash
clearplaque run
```

Code: [`src/clearplaque/shape.py`](../../src/clearplaque/shape.py).
Tests: [`tests/test_shape.py`](../../tests/test_shape.py).
