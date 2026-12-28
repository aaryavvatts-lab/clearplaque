# Project 3: Find the clasp

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects/03-find-the-clasp/notebook.ipynb)

**Question:** what locks each fibril together?

A salt bridge forms when a negatively charged side chain (aspartate D or glutamate E)
sits next to a positively charged one (lysine K or arginine R). The 2005 model put a
salt bridge between aspartate 23 and lysine 28 at the heart of the fibril. This project
maps every salt bridge in every structure and asks which fibrils actually use that clasp.

## What it does

1. Finds every acid–base pair within 4.0 Å, measured between the charged oxygens and
   nitrogens. The free ends of the peptide count too, when the true first or last residue
   is in the file.
2. Labels each bridge by where it reaches: **within** one molecule, to the **next** layer
   up or down, **far** (two or more layers away), or **across** to the other stack.
3. Measures D23–K28 three ways: inside one molecule, D23 below to K28 above, and D23
   above to K28 below.

## Results

![The D23–K28 clasp between layers](../../figures/03-clasp.png)

- **2BEG:** D23 on one molecule reaches K28 on the next molecule up at **2.6 Å**, and
  2.5 Å for the other three pairs, the same as the original post. Inside one molecule the
  gap is wider (3.4 to 14.9 Å). The clasp links layers, not a molecule to itself.
- Across all 10 models of 2BEG, every neighbouring pair of layers carries the clasp.
- **None of the patient-brain fibrils use it.** 7Q4M is held by the end of the chain
  (A42) bonding to K28 across the two stacks. 6SHS uses E11–K16. 7Q4B has no salt bridge
  at all under 4 Å.
- Newer lab fibrils lock themselves another way too. In 2MXU and 5KK3 the chain's end
  (A42) bonds to K28 in the same molecule. Both papers describe this.

## Run it

```bash
clearplaque run 2BEG
```

Code: [`src/clearplaque/clasp.py`](../../src/clearplaque/clasp.py).
Tests: [`tests/test_clasp.py`](../../tests/test_clasp.py).
