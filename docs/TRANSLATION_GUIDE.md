# Lean → Rocq translation guide (lean_workbook_256)

Switch: `rocq-analysis` (ocaml 5.2.1). Verified via rocq-mcp.

## Golden rule
**Statement faithfulness > provability.** Never weaken, strengthen, or
"fix" a statement to make it provable. If you cannot prove it, keep a
faithful statement with `Admitted` (status `stated`). A wrong-but-proved
statement is a failure; a correct-but-unproved one is a success.

## Library policy (use the lightest that works)
1. **stdlib reals** (default): `From Stdlib Require Import Reals Psatz.`
   then `Open Scope R_scope.` Covers almost all real algebra/inequalities.
   - `From Stdlib`, NOT `From Coq` (the latter is deprecated).
   - `Psatz` gives `lia lra nia nra`; `ring`/`field` are available on `R`.
2. **integers/nats**: `From Stdlib Require Import ZArith Lia.` (`Z`, scope
   `Z_scope`) or `Arith Lia` (`nat`).
3. **complex**: `From Coquelicot Require Import Complex.` — `C` is the type,
   `Cmod z` the modulus/norm (Lean `‖z‖`), `RtoC` injects `R→C`, `Re`/`Im`,
   operations in `C_scope` (`Cplus Cmult Cpow`...). mathcomp `complex` is
   NOT installed.
4. **only if genuinely needed**: `From mathcomp Require Import all_ssreflect
   all_algebra.` / mathcomp-analysis (`From mathcomp Require Import
   all_analysis.`). Heavy imports — avoid unless the math needs bigops over
   finite sets, measure/topology, etc.

## Type mapping
| Lean | Rocq |
|------|------|
| `ℕ` | `nat` |
| `ℤ` | `Z` (ZArith) |
| `ℚ` | `Q` (QArith) — or `R` if used analytically |
| `ℝ` | `R` (Reals) |
| `ℂ` | `C` (Coquelicot) |
| `Real.sqrt x` | `sqrt x` |
| `‖z‖` on ℂ | `Cmod z` |
| `‖x‖`/`|x|` on ℝ | `Rabs x` |
| `x ^ n` (n:ℕ) | `x ^ n` (`pow : R->nat->R`, matches) |
| real exponent `x ^ y` | `Rpower x y` |
| `∑ i in A, f i` | mathcomp `\sum_(i <- A) f i` (needs all_algebra) — or restate without the Finset if faithful |
| `∏` | `\prod_...` similarly |

## CRITICAL: coercion & subtraction semantics
Lean inserts coercions silently. The subtraction in `Real.sqrt (n - 2)`
with `n : ℕ` is **real** subtraction after `n` is cast to ℝ (because
`Real.sqrt : ℝ → ℝ` forces the argument to ℝ) — NOT truncated nat
subtraction. Translate as `sqrt (INR n - 2)`, with real `-`.
- Cast `nat→R` is `INR`, `Z→R` is `IZR`.
- Determine each operator's type from its surrounding context, exactly as
  Lean elaboration would. When a nat var sits inside a real expression, all
  arithmetic around it is real once the cast is inserted.
- Lean `a / b` and `a⁻¹` follow the junk convention `x/0 = 0`; Rocq Reals
  agree (`Rinv 0 = 0`), so divisions translate directly.
- Lean ℕ subtraction (when genuinely in ℕ) is truncated; Rocq `nat` `-` is
  truncated too — matches.

## Proof toolbox (attempt, then fall back to Admitted)
- Polynomial identities: `intros; ring` (or `field` for rational, may need
  nonzero side-goals discharged with `lra`/`nra`).
- Linear (in)equalities: `lra` (reals), `lia` (ints/nats).
- Nonlinear (in)equalities: `nra` / `nia`. For hypothesis-driven quartic
  identities, derive an intermediate equality then `nra` (squaring trick).
- Try the battery via `rocq_step_multi`: `["ring.","field.","lra.","nra.",
  "lia.","nia.","auto.","reflexivity.","ring_simplify; nra."]`.
- Existence / hard analysis / Finset-sum goals: usually leave `Admitted`.

## Verification protocol (rocq-mcp)
Load tools first:
`ToolSearch("select:mcp__rocq-mcp__rocq_compile,mcp__rocq-mcp__rocq_start,mcp__rocq-mcp__rocq_check,mcp__rocq-mcp__rocq_step_multi,mcp__rocq-mcp__rocq_verify")`.
- Iterate with `rocq_start(preamble=...)` (imports stay warm) + `rocq_check`
  / `rocq_step_multi` on the returned `state_id`.
- Every statement MUST type-check: compile it with `Proof. Admitted.` via
  `rocq_compile` — `success:true` ⇒ statement is well-formed.
- Every claimed proof MUST be confirmed: `rocq_compile` the full file
  (`Proof. <tactics> Qed.`) AND `rocq_verify` (catches Admitted/axiom/
  statement-mismatch). Only then mark `proved`.

## Output `.v` file shape
```
<imports>
<Open Scope ...>

Theorem <lean_name> <binders> : <conclusion>.
Proof. <tactics>. Qed.   (* or: Proof. Admitted. *)
```
Keep the original Lean theorem name.
