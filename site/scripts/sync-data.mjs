// Copies the analysis results into the site and boils them down to what the pages show.
// Runs before every build. If ../results is missing (site deployed on its own), the
// committed copy in data/site.json is used as is.
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const results = join(here, "..", "..", "results");
const out = join(here, "..", "data", "site.json");

if (!existsSync(join(results, "summary.json"))) {
  console.log("sync-data: ../results not found, keeping committed data/site.json");
  process.exit(0);
}

const read = (f) => JSON.parse(readFileSync(join(results, f), "utf8"));
const summary = read("summary.json");
const similarity = read("similarity.json");

mkdirSync(join(here, "..", "public", "structures"), { recursive: true });
for (const f of readdirSync(join(results, "structures"))) {
  copyFileSync(join(results, "structures", f), join(here, "..", "public", "structures", f));
}

const structures = summary.rows.map((row) => {
  const r = read(`${row.pdb_id}.json`);
  const { meet, ladder, clasp, shape, control, metadata } = r;
  const perModelMedians = ladder.per_model.map((m) => m.median);
  return {
    id: row.pdb_id,
    nickname: row.nickname,
    group: row.group,
    groupLabel: row.group_label,
    peptide: row.peptide,
    method: metadata.method,
    resolution: metadata.resolution_angstrom,
    released: metadata.released,
    title: metadata.title,
    citation: metadata.citation,
    meet: {
      models: meet.models,
      molecules: meet.molecules,
      protofilaments: meet.protofilaments,
      stacks: meet.stacks,
      first: meet.first_residue,
      last: meet.last_residue,
      residues: meet.residues_per_molecule,
      length: meet.peptide_length,
      modelled: meet.modelled_fraction,
      wellFirst: meet.well_defined_first,
      wellLast: meet.well_defined_last,
      wellResidues: meet.well_defined_residues,
      spread: meet.residue_spread
        ? Object.entries(meet.residue_spread).map(([k, v]) => [Number(k), v])
        : null,
      sequence: meet.sequence,
      hydrophobic: meet.hydrophobic,
      chainDifferences: meet.chain_differences,
    },
    ladder: {
      m1Mean: ladder.model_1.mean,
      m1Sd: ladder.model_1.sd,
      m1Median: ladder.model_1.median,
      pooledMedian: ladder.ensemble.pooled.median,
      inLadder: ladder.ensemble.pooled_in_ladder_fraction,
      hbondMedian: ladder.model_1.hbond_median,
      hbondUnder35: ladder.model_1.hbond_fraction_under_3_5,
      rise: ladder.ensemble.rise_mean_of_model_means,
      models: ladder.ensemble.models,
      minModelMean: ladder.ensemble.min_model_mean,
      maxModelMean: ladder.ensemble.max_model_mean,
      minModelMedian: Math.min(...perModelMedians),
      maxModelMedian: Math.max(...perModelMedians),
      profile: Object.entries(ladder.profile).map(([k, v]) => [Number(k), v]),
    },
    clasp: {
      byRelation: clasp.per_model_by_relation,
      types: clasp.bridge_types.map((t) => ({
        kind: t.kind, relation: t.relation, perModel: t.mean_per_model, share: t.share,
        distance: t.median_distance,
      })),
      d23k28: clasp.d23_k28,
    },
    shape: {
      middleChain: shape.middle_chain,
      middleBeta: shape.middle_chain_beta,
      middleAngles: shape.middle_chain_angles,
      betaBox: shape.beta_box_fraction,
      dssp: shape.dssp_strand_fraction,
      crossSection: shape.cross_section,
      rama: row.pdb_id === summary.anchor
        ? shape.ramachandran_model_1.map((p) => [p.phi, p.psi, p.chain === shape.middle_chain ? 1 : 0])
        : null,
    },
    control: {
      profile: Object.entries(control.model_1.profile)
        .map(([k, v]) => [Number(k), v.median]).sort((a, b) => a[0] - b[0]),
      matched: control.model_1.mismatched.matched_mean,
      mismatched: control.model_1.mismatched.mismatched_mean,
      hbondCounts: control.model_1.hbond.counts,
      hbondShareM1: control.model_1.hbond.share_in_register,
      hbondShare: control.hbond_share_in_register,
      models: control.models,
      modelsInRegister: control.models_in_register,
      verdict: control.verdict,
    },
    nearestFold: row.nearest_fold,
    nearestFoldRmsd: row.nearest_fold_rmsd,
    rmsdToAnchor: row.rmsd_to_anchor,
    d23k28Between: row.d23_k28_between_layers,
    d23k28LayersApart: row.d23_k28_layers_apart,
  };
});

const pairs = {};
for (const [k, v] of Object.entries(similarity.pairs)) {
  pairs[k] = { rmsd: v.rmsd, overlap: v.contact_overlap, common: v.common_residues };
}

writeFileSync(out, JSON.stringify({
  anchor: summary.anchor,
  groups: summary.groups,
  headline: summary.headline,
  structures,
  similarity: { ids: similarity.ids, pairs },
}) + "\n");
console.log(`sync-data: wrote ${structures.length} structures to data/site.json`);
