# Project 1: Meet the fibril

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/01-meet-the-fibril/notebook.ipynb)

**Question:** what is actually inside a fibril structure file?

A PDB entry is a list of atoms. Before measuring anything, this project reads each file
and answers the basics: how many molecules, how they stack, which part of the peptide is
built into the model, which part the data pins down, and what that stretch is made of.

## What it does

1. Reads the mmCIF file with gemmi and drops hydrogens, water and alternate positions.
2. Finds which molecules stack on top of which, using backbone contacts (an N on one
   molecule within 3.5 Å of an O on another). Real neighbours share 12 to 41 of these;
   any other pair shares 3 at most, so the split is clean.
3. Reports the residue range, checks the sequence against human Aβ, and counts the
   water-avoiding, or hydrophobic, residues: A, V, I, L, M, F, W and C.
4. For NMR entries, which hold several models, measures how far each residue's Cα moves
   from one model to the next. Residues that stay within 2 Å are **well defined**: every
   model puts them in the same place.

## Results

![Which residues are in each fibril, and which are well defined](../../figures/01-meet.png)

- **2BEG** has 5 molecules in one stack, each 26 residues long (17–42). The sequence is
  LVFFAEDVGSNKGAIIGLMVGGVVIA, and 16 of the 26 residues are hydrophobic. This matches
  the original post exactly.
- The newer structures are bigger and more complete. 2NAO, 5OQV, 6SHS, 8EZE and 2M4J
  include the whole peptide in the model, from residue 1 to the end.
- In the NMR models the loose front end varies the most. 2NAO's first 13 residues splay
  apart between models by up to 10 Å; from residue 14 on, every model agrees. 2BEG is
  well defined over all 26 of its residues.
- Most fibrils have **two stacks side by side**, called protofilaments. 2M4J has three. 2BEG
  and 2MXU have one.
- Every chain in every structure matches the human Aβ sequence. The one oddity: in 8EZE,
  model 7 is missing the last residue of chain D.

## Run it

```bash
clearplaque run 2BEG
```

Code: [`src/clearplaque/meet.py`](../../src/clearplaque/meet.py),
[`src/clearplaque/stacks.py`](../../src/clearplaque/stacks.py).
Tests: [`tests/test_meet.py`](../../tests/test_meet.py),
[`tests/test_stacks.py`](../../tests/test_stacks.py).
