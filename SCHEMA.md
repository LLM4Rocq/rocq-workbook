# rocq_workbook_10k.jsonl

The consolidated Rocq workbook: **10,000 problems**, each pairing the original Lean (lean_workbook)
statement/proof with our faithful, type-checked Rocq translation and (where available) a Rocq proof.
One JSON object per line. Built by `/tmp/build_consolidated.py` from `lean_workbook.json`,
`rocq/full/bulk_statements.jsonl`, `rocq/workbook/batch_*.jsonl`, and Goedel-LM/Lean-workbook-proofs.

## Coverage
- Rocq statement: **10,000 / 10,000** (all coqc type-check)
- Rocq proof: **2,478** (`rocq_proved=true`; the proof block is extracted from the verified `.v`'s main
  theorem and ends in `Qed`/`Defined` — `Admitted` and helper-lemma proofs are excluded)
- Lean statement: **10,000**
- Lean proof: **9,932** (5,854 from the lean_workbook `proof` field, 4,078 from Goedel; 68 have a Lean
  statement but no Lean proof — these are all proved in Rocq)
- Both a Rocq proof and a Lean proof: **2,411**
- Natural-language statement: 10,000

## Fields
| field | meaning |
|---|---|
| `name` | lean_workbook id (unique key) |
| `natural_language_statement` | original problem text (Lean dataset) |
| `lean_statement` | original Lean `formal_statement` (`:= by sorry`) |
| `lean_proof` | primary original Lean proof (tactic block); `""` if none |
| `lean_proof_source` | `orig` (lean_workbook `proof`) \| `goedel` \| `""` |
| `lean_proofs` | all original candidate proofs (list) |
| `lean_proof_full_file` | self-contained compilable Lean file (Goedel source only), else `""` |
| `lean_has_proof` | bool |
| `tags`, `answer`, `split` | original lean_workbook fields (`tags` may be null) |
| `domain`, `difficulty` | our labels (domain from tags+heuristic; difficulty by complexity percentile) |
| `rocq_imports`, `rocq_preamble`, `rocq_statement` | the Rocq translation (assemble to a `.v` with these) |
| `rocq_proof` | full `Proof. … Qed.`; `""` if `status=stated` |
| `rocq_proved` | bool |
| `rocq_library` | `stdlib` \| `coquelicot` \| `mathcomp` \| `mathcomp-analysis` \| `other` |
| `rocq_faithful` | `exact` \| `approximate` (vs the Lean) |
| `rocq_faithfulness_note` | translator/audit note; prefixed `[AUDIT-FIX]` or `[REPLACEMENT]` where applicable |
| `rocq_vfile` | path the `.v` is written to by `provenance/materialize.py` (`v/<name>.v`); the `.v` files are not shipped — run the materializer to generate them |
| `rocq_track` | `bulk` (7,446) \| `workbook` (2,554, the proof-bearing audited batches) |
| `is_replacement` | true for the 383 statements that replaced audited source-defects |
| `audit_fixed` | true for the 172 statements corrected by the correctness audit |

## Provenance / quality
- All Rocq statements passed coqc. The set went through a full correctness audit: 172 mistranslations
  were fixed and 383 vacuous/trivial-source statements were replaced with fresh proof-bearing ones
  (see `AUDIT_STATE.md`, `REPLACE_STATE.md`, `AUDIT_ERROR_TAXONOMY.md`).
- To rebuild: Goedel proofs are fetched to `/tmp/goedel_proofs.json` (regenerable from HuggingFace).
