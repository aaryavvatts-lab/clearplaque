"""Download the panel from the RCSB Protein Data Bank and check every file.

``data/manifest.json`` records the SHA-256 of each file the first time it is fetched. Later
runs refuse to use a file whose checksum no longer matches, so every number in
``results/`` can be traced to exact input bytes.

``data/metadata/<ID>.json`` keeps the facts used for citations (title, authors, journal,
year, DOI, method, resolution) exactly as the RCSB reports them.
"""

from __future__ import annotations

import hashlib
import json
import ssl
import urllib.request
from pathlib import Path

from clearplaque.panel import IDS

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
STRUCTURES = DATA / "structures"
METADATA = DATA / "metadata"
MANIFEST = DATA / "manifest.json"

CIF_URL = "https://files.rcsb.org/download/{id}.cif"
ENTRY_URL = "https://data.rcsb.org/rest/v1/core/entry/{id}"
HEADERS = {"User-Agent": "clearplaque/1.0"}


class ChecksumError(RuntimeError):
    pass


def _ssl_context() -> ssl.SSLContext:
    # Some Python builds ship without system certificates; certifi's bundle keeps
    # certificate checks switched on everywhere.
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:  # pragma: no cover
        return ssl.create_default_context()


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=120, context=_ssl_context()) as resp:  # noqa: S310
        return resp.read()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def _summarise_entry(raw: dict) -> dict:
    cite = next((c for c in raw.get("citation", []) if c.get("id") == "primary"), {})
    info = raw.get("rcsb_entry_info", {})
    res = info.get("resolution_combined") or [None]
    return {
        "pdb_id": raw["rcsb_id"],
        "title": raw.get("struct", {}).get("title"),
        "method": raw.get("exptl", [{}])[0].get("method"),
        "resolution_angstrom": res[0],
        "models_deposited": info.get("deposited_model_count"),
        "chains_deposited": info.get("deposited_polymer_entity_instance_count"),
        "released": raw.get("rcsb_accession_info", {}).get("initial_release_date", "")[:10],
        "citation": {
            "title": cite.get("title"),
            "authors": cite.get("rcsb_authors", []),
            "journal": cite.get("rcsb_journal_abbrev") or cite.get("journal_abbrev"),
            "year": cite.get("year"),
            "volume": cite.get("journal_volume"),
            "first_page": cite.get("page_first"),
            "doi": cite.get("pdbx_database_id_DOI"),
            "pubmed": cite.get("pdbx_database_id_PubMed"),
        },
    }


def fetch(ids: tuple[str, ...] = IDS, refresh_metadata: bool = False) -> dict:
    """Download any missing structures and metadata, then verify every checksum."""
    STRUCTURES.mkdir(parents=True, exist_ok=True)
    METADATA.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    for pid in ids:
        path = STRUCTURES / f"{pid}.cif"
        if not path.exists():
            path.write_bytes(_get(CIF_URL.format(id=pid)))
        digest = sha256(path)
        if pid in manifest and manifest[pid]["sha256"] != digest:
            raise ChecksumError(
                f"{pid}.cif does not match data/manifest.json; delete it and fetch again"
            )
        manifest[pid] = {
            "file": f"data/structures/{pid}.cif",
            "url": CIF_URL.format(id=pid),
            "sha256": digest,
            "bytes": path.stat().st_size,
        }
        meta_path = METADATA / f"{pid}.json"
        if refresh_metadata or not meta_path.exists():
            raw = json.loads(_get(ENTRY_URL.format(id=pid)))
            meta_path.write_text(json.dumps(_summarise_entry(raw), indent=2, ensure_ascii=False))
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=2) + "\n")
    return manifest


def verify(ids: tuple[str, ...] = IDS) -> None:
    """Raise if any structure is missing or differs from the recorded checksum."""
    manifest = load_manifest()
    for pid in ids:
        path = STRUCTURES / f"{pid}.cif"
        if pid not in manifest:
            raise ChecksumError(f"{pid} is not in data/manifest.json; run `clearplaque fetch`")
        if not path.exists():
            raise ChecksumError(f"{path} is missing; run `clearplaque fetch`")
        if sha256(path) != manifest[pid]["sha256"]:
            raise ChecksumError(f"{pid}.cif does not match data/manifest.json")


def metadata(pdb_id: str) -> dict:
    return json.loads((METADATA / f"{pdb_id}.json").read_text())
