# ClearPlaque

Five small projects that measure the protein fibrils found in Alzheimer's plaques, using
nothing but public structure files and Python.

The plaques in an Alzheimer's brain are built from a short peptide called amyloid-beta
(Aβ). Thousands of copies stack into long, rope-like fibrils. In 2005 a group in Zürich
published a 3D model of one of these fibrils (PDB entry
[2BEG](https://www.rcsb.org/structure/2BEG)), and it became the picture in textbooks.
Since then, fibrils have been pulled straight out of patients' brains and solved too.

ClearPlaque runs the same five checks on 11 structures, from that 2005 model through
fibrils taken from patient brain tissue, and asks one plain question: **does the
textbook model look like what is actually in Alzheimer's brains?**

Website: **https://clearplaque.vercel.app**

## The five projects

| # | Project | Question | Main result |
|---|---------|----------|-------------|
| 1 | [Meet the fibril](projects/01-meet-the-fibril) | What is in the file? | 5 to 18 stacked molecules per structure, and which residues each model pins down |
| 2 | [Measure the ladder](projects/02-measure-the-ladder) | How far apart are the layers? | 4.70 to 5.12 Å (median), in every structure |
| 3 | [Find the clasp](projects/03-find-the-clasp) | What locks each fibril together? | No patient-brain fibril uses the D23–K28 clasp between layers |
| 4 | [Check the shape](projects/04-check-the-shape) | How does each layer fold? | The brain Aβ42 folds are S-shaped and match newer lab folds, not 2BEG |
| 5 | [Run the control](projects/05-run-the-control) | Is the stacking real, or chance? | All 11 stack in register: each molecule sits right on its twin |

## The structures

| PDB | Where it came from | Peptide | Method | Paper |
|-----|--------------------|---------|--------|-------|
| 2BEG | Grown in the lab | Aβ42 | NMR | Lührs et al., *PNAS* 2005 |
| 2MXU | Grown in the lab | Aβ42 | NMR | Xiao et al., *Nat Struct Mol Biol* 2015 |
| 5KK3 | Grown in the lab | Aβ42 | NMR | Colvin et al., *J Am Chem Soc* 2016 |
| 2NAO | Grown in the lab | Aβ42 | NMR | Wälti et al., *PNAS* 2016 |
| 5OQV | Grown in the lab | Aβ42 | cryo-EM, 4.0 Å | Gremer et al., *Science* 2017 |
| 2LMN | Grown in the lab | Aβ40 | NMR | Paravastu et al., *PNAS* 2008 |
| 7Q4B | Taken from patient brains (type I) | Aβ42 | cryo-EM, 2.5 Å | Yang et al., *Science* 2022 |
| 7Q4M | Taken from patient brains (type II) | Aβ42 | cryo-EM, 2.8 Å | Yang et al., *Science* 2022 |
| 6SHS | Taken from patient brain tissue | Aβ40 | cryo-EM, 4.4 Å | Kollmer et al., *Nat Commun* 2019 |
| 8EZE | Grown from patient-brain seeds | Aβ42 | cryo-EM, 2.76 Å | Lee et al., *PNAS* 2023 |
| 2M4J | Grown from patient-brain seeds | Aβ40 | NMR | Lu et al., *Cell* 2013 |

Full citations with DOIs are in [`data/metadata/`](data/metadata) and on the website.

## Run it yourself

You need Python 3.10 or newer.

```bash
git clone https://github.com/aaryavvatts-lab/clearplaque.git
cd clearplaque
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
clearplaque fetch      # downloads the 11 structures from the RCSB PDB and checks them
clearplaque run        # runs all five projects and writes results/
clearplaque figures    # draws the figures in figures/
pytest                 # 170 tests, including an exact match to the original numbers
```

Every project also has a notebook you can open in Google Colab with no setup.

## How it is built

```
src/clearplaque/
  fetch.py      download from RCSB, check SHA-256 against data/manifest.json
  structure.py  read mmCIF files with gemmi
  stacks.py     find the stacked layers from backbone N–O contacts
  meet.py       project 1
  ladder.py     project 2
  clasp.py      project 3
  shape.py      project 4
  control.py    project 5
  summary.py    lab-versus-brain comparison
  export.py     writes results/*.json (the website reads these)
  figures.py    writes figures/*.png
tests/          unit tests on built geometry with known answers, plus real-structure checks
results/        every number on the website comes from here
site/           the website
```

Layers are found from backbone contacts between molecules, not from the order chains are
listed in a file. That matters for fibrils with two stacks side by side, where chain
letters jump back and forth between the stacks.

## Credits

Inspired by a post from [@vardhan.bio](https://www.instagram.com/vardhan.bio/).
Structures from the [RCSB Protein Data Bank](https://www.rcsb.org). All code here was
written for this project.

## License

MIT. See [LICENSE](LICENSE).
