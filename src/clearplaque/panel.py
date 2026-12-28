"""The eleven fibril structures compared in every project.

Where each sample came from is taken from the primary paper of each entry:

* lab        - synthetic peptide grown into fibrils in a test tube
* brain      - fibrils extracted directly from the brain tissue of people with Alzheimer's
* seeded     - synthetic peptide grown on seeds extracted from Alzheimer's brain tissue,
               which copies the brain fibril's structure
"""

from __future__ import annotations

from dataclasses import dataclass

GROUP_LABELS = {
    "lab": "Grown in the lab",
    "brain": "Taken from patient brains",
    "seeded": "Grown from patient-brain seeds",
}


@dataclass(frozen=True)
class Entry:
    pdb_id: str
    group: str  # one of GROUP_LABELS
    peptide: str  # "Aβ42" or "Aβ40"
    nickname: str  # short plain-language name used on the website

    @property
    def length(self) -> int:
        return 42 if self.peptide == "Aβ42" else 40

    @property
    def group_label(self) -> str:
        return GROUP_LABELS[self.group]


ANCHOR = "2BEG"

PANEL: tuple[Entry, ...] = (
    Entry("2BEG", "lab", "Aβ42", "The 2005 textbook model"),
    Entry("2MXU", "lab", "Aβ42", "Lab fibril, 2015"),
    Entry("5KK3", "lab", "Aβ42", "Lab fibril, 2016 (Colvin)"),
    Entry("2NAO", "lab", "Aβ42", "Lab fibril, 2016 (Wälti)"),
    Entry("5OQV", "lab", "Aβ42", "Lab fibril, 2017 cryo-EM"),
    Entry("2LMN", "lab", "Aβ40", "Lab Aβ40 fibril, 2008"),
    Entry("7Q4B", "brain", "Aβ42", "Patient brain, type I"),
    Entry("7Q4M", "brain", "Aβ42", "Patient brain, type II"),
    Entry("6SHS", "brain", "Aβ40", "Patient brain, Aβ40"),
    Entry("8EZE", "seeded", "Aβ42", "Brain-seeded Aβ42"),
    Entry("2M4J", "seeded", "Aβ40", "Brain-seeded Aβ40"),
)

BY_ID = {e.pdb_id: e for e in PANEL}
IDS = tuple(e.pdb_id for e in PANEL)
