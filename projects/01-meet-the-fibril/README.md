# Project 1: Meet the fibril

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/01-meet-the-fibril/notebook.ipynb)

**Question:** what is actually inside a fibril structure file?

A PDB entry is a list of atoms. Before measuring anything, this project reads each file
and answers the basics: how many molecules, how they stack, which part of the 42-residue
peptide is ordered, and what that ordered stretch is made of.

## What it does

1. Reads the mmCIF file with gemmi and drops hydrogens, water and alternate positions.
2. Finds which molecules stack on top of which, using backbone hydrogen bonds (an N on one
   molecule within 3.5 Å of an O on another). Real neighbours share 12 to 41 of these
   bonds; any other pair shares one at most, so the split is clean.
3. Reports the residue range, checks the sequence against human Aβ42, and counts the
   water-avoiding (hydrophobic) residues: A, V, I, L, M, F, W and C.

## Results

![Which residues are ordered in each fibril](../../figures/01-meet.png)

- **2BEG** has 5 molecules in one stack, each 26 residues long (17–42). The sequence is
  LVFFAEDVGSNKGAIIGLMVGGVVIA, and 16 of the 26 residues are hydrophobic. This matches
  the original post exactly.
- The newer structures are bigger and more complete. 2NAO, 5OQV, 6SHS, 8EZE and 2M4J
  resolve the whole peptide, from residue 1 to the end.
- Most fibrils have **two stacks side by side** (protofilaments). 2M4J has three. 2BEG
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
