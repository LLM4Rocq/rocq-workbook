# Rocq Workbook — 10,000 problems

A Rocq/Coq translation of the **lean_workbook** competition-math dataset: 10,000 problems, each
pairing the original Lean statement (and proof, where available) with a faithful, **type-checked**
Rocq statement and — for a subset — a machine-checked Rocq proof.

Every Rocq statement compiles under Coq/Rocq (verified with `coqc` on the `rocq-analysis` opam switch:
stdlib `Reals`/`Psatz`/`ZArith`, `Coquelicot`, `mathcomp`/`mathcomp-analysis`).

## Contents

```
rocq-workbook-dataset/
├── README.md                  ← you are here
├── SCHEMA.md                  ← full field-by-field description of the JSONL
├── rocq_workbook_10k.jsonl    ← the dataset, one JSON object per problem (the single source of truth)
├── docs/
│   ├── TRANSLATION_GUIDE.md       Lean→Rocq conventions used by the translators
│   ├── AUDIT_ERROR_TAXONOMY.md    catalogue of translation + source defects found in the audit
│   └── LEAN_SOURCE_ERRORS.md      the most common defects in the *original* Lean statements
└── provenance/
    ├── materialize.py             regenerates the 10,000 .v files from the JSONL
    ├── build_consolidated.py      rebuilds rocq_workbook_10k.jsonl from sources
    └── source_defects_replaced.json  the 383 vacuous/trivial source statements that were replaced
```

The `.v` files are **not shipped** — they are fully reconstructible from the JSONL
(`rocq_imports` + `rocq_preamble` + `rocq_statement` + `rocq_proof`). Run
`python provenance/materialize.py` to write all 10,000 of them to `v/<name>.v`.

## By the numbers

| | |
|---|---|
| Problems | **10,000** |
| Rocq statements (all type-check) | **10,000** |
| Rocq proofs (`rocq_proved`, machine-checked `Qed`) | **2,478** |
| Original Lean statements | **10,000** |
| Original Lean proofs (`lean_has_proof`) | **9,932** (5,854 lean_workbook + 4,078 Goedel) |
| Both a Rocq and a Lean proof | **2,411** |

**Libraries:** stdlib 8,936 · mathcomp 694 · coquelicot 321 · mathcomp-analysis 49.
**Difficulty:** easy 1,832 · medium 6,429 · hard 1,739.
**Domains:** inequality 2,890 · algebra 2,251 · number_theory 1,568 · trigonometry 1,232 ·
functional_eq 598 · calculus_analysis 575 · equation_solving 437 · combinatorics_prob 323 · other 126.

## Using it

**Load the dataset:**
```python
import json
data = [json.loads(l) for l in open("rocq_workbook_10k.jsonl")]
proved = [r for r in data if r["rocq_proved"]]          # 2,478 with a Rocq proof
```

**Generate the `.v` files and compile** (each `.v` is standalone):
```bash
python provenance/materialize.py      # writes v/<name>.v for all 10,000 problems
coqc v/lean_workbook_13958.v          # statement-only files end in `Proof. Admitted.`
```
Every materialized `.v` is `rocq_imports` + `rocq_preamble` + `rocq_statement` + (`rocq_proof` or
`Proof. Admitted.`) — verified to compile 10,000/10,000. See `SCHEMA.md` for every field.

## Quality / provenance

The Rocq statements went through a full **correctness audit** (two-stage: cheap fidelity check +
adversarial verification that reproduces each defect in Rocq). As a result:

- **172** statements were **corrected** (`audit_fixed=true`) — coercion collapses, ℝ-vs-ℤ/ℕ domain
  errors, nat truncated subtraction, operator/boundary slips. See `docs/AUDIT_ERROR_TAXONOMY.md`.
- **383** statements whose *original Lean* was vacuously/trivially true (contradictory hypotheses, goal
  = a hypothesis) were **removed and replaced** (`is_replacement=true`) with fresh proof-bearing
  problems — distribution-matched and re-screened (coqc + vacuity + triviality + coercion).
  The removed originals are listed in `provenance/source_defects_replaced.json`.

The two `*_track` provenance values: **bulk** (7,446 — statement-only translation) and **workbook**
(2,554 — the proof-bearing audited batches that most Rocq proofs come from).

## Caveats

- `domain`/`difficulty` are heuristic labels (domain from Lean tags, difficulty by a complexity
  percentile), applied uniformly across all 10k.
- Original Lean proofs are provided as-is from lean_workbook (`lean_proofs`, a list of candidate
  tactic proofs) and Goedel (`lean_proof_full_file`, a self-contained compilable file); they are not
  re-verified here.
- 68 problems have a Lean statement but no Lean proof (all 68 are proved in Rocq).

To rebuild `rocq_workbook_10k.jsonl`, run `provenance/build_consolidated.py` (needs the source repo
plus the Goedel proof cache, regenerable from HuggingFace `Goedel-LM/Lean-workbook-proofs`).
