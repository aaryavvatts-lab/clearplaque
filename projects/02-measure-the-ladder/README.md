# Project 2: Measure the ladder

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/02-measure-the-ladder/notebook.ipynb)

**Question:** how far apart are the layers of a fibril?

The molecules in a fibril stack like the rungs of a ladder. X-ray diffraction of
amyloid has shown a 4.7 to 4.8 Å repeat since the 1960s. This project measures that
spacing directly from the atoms, then checks it against the bonds that hold the layers
together.

## What it does

1. **Cα spacing.** For every residue, the distance from its Cα atom to the Cα of the same
   residue one layer up. This is the number in the original post.
2. **Hydrogen-bond length.** The distance from each backbone N to the C=O it bonds with
   on the next layer. These bonds hold the ladder together, and real ones are 2.8 to
   3.7 Å long, so this checks the layers are bonded, not just near each other.
3. **Rise along the axis.** The part of each Cα step that points along the fibril's long
   axis, which is the average direction of every stack. The fibril twists, so this is a little
   shorter than the full step.

NMR entries hold several models, and 2BEG has 10. Every model is measured, not just the
first. Loops and loose ends can drift apart, so each structure also reports its median
and the share of residues that sit within 5.5 Å of their twin.

## Results

![Layer spacing in 2BEG and across all 11 fibrils](../../figures/02-ladder.png)

- **2BEG, model 1: 4.66 ± 0.22 Å**, the same as the original post. Across all 10 models
  the average ranges from 4.63 to 4.71 Å.
- The hydrogen bonds in 2BEG have a median length of 2.76 Å, and 96% are shorter than
  3.5 Å. The rise along the axis is 4.64 Å.
- **Across all 11 structures the median spacing is 4.70 to 5.12 Å.** Lab, brain and
  brain-seeded fibrils all fall in the same band.

## Run it

```bash
clearplaque run 2BEG
```

Code: [`src/clearplaque/ladder.py`](../../src/clearplaque/ladder.py).
Tests: [`tests/test_ladder.py`](../../tests/test_ladder.py).
