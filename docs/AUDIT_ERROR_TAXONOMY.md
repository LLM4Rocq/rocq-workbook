# Formalization errors that make problems unsolvable

*Derived from the correctness audit of the Lean→Rocq translation (lean_workbook bulk set).
Audit = cheap fidelity check + rocq-mcp probe (Sonnet), each flag then adversarially **verified**
by an independent Opus agent that reproduces the defect in Rocq (counterexample / vacuity) or clears it.*

## Scope of the evidence
Counts below are **verified flags** (the audit's first-pass flag rate was ~6–8%; this doc reports only
what survived verification). Verification is still in progress — ~319 of the newest flags are not yet
checked — so treat the *proportions* as stable and the *absolute totals* as a lower bound.

| | verified so far |
|---|---|
| Confirmed **translation defects** (Rocq ≠ Lean → statement false/different) | **94** |
| Confirmed **faithful-but-unsolvable** (Rocq mirrors a Lean source that is itself vacuous/trivial) | **192** |
| False alarms (statement is actually fine) | 5 |
| Pending verification | ~319 |

There are **two fundamentally different failure modes**, and they need different remedies:

- **A. Translation defects** — the bug is *ours*. The Rocq statement diverges from the Lean, usually
  turning a true (often trivial) Lean theorem into a **false** or materially different Rocq one. These
  are **fixable**: re-translate faithfully. All 94 have a coqc-checked corrected statement.
- **B. Faithful-but-unsolvable** — the bug is in the *source*. The Rocq is a correct mirror of a Lean
  statement whose hypotheses are contradictory (vacuously true) or whose conclusion restates a
  hypothesis (trivially true). **No translation fix applies**; the problem simply has no real content.
  These are the keep-or-replace candidates.

---

## A. Translation defects (the problem becomes *false*) — 94 verified

Ranked by frequency.

### A1. Rational/real exponent coercion-collapse — **52** (most common defect by far)
In Lean a literal exponent like `^(1/3)` or `^(1/4)` elaborates `1/3` as **nat division = 0**, so the
term collapses to `x^0 = 1`. A faithful Rocq rendering must use nat-power (which also collapses). The
translator instead reached for `Rpower`, producing a genuine cube/fourth root — a **materially harder,
different, and usually false** claim.

```coq
(* lean_workbook_plus_71584 *)
ORIG:  ... >= 3 * Rpower ((a^3 + b^3 + c^3) / (3*a*b*c)) (1 / 4).   (* real 4th root — wrong *)
FIX :  ... >= 3 * ((a^3 + b^3 + c^3) / (3*a*b*c)) ^ (1 / 4).        (* nat pow ⇒ ^0 = 1, faithful *)
```
**Why unsolvable:** the `Rpower` version is a non-trivial inequality that is often simply not true (and
was never what the Lean asked). **Fix:** render the exponent as nat-power.

### A2. Wrong domain — ℝ used where Lean means ℤ/ℕ — **3 + several in pending**
Lean auto-binds free variables in a bare statement to a **discrete** type (ℕ/ℤ), and the Mathlib proof
uses `omega`/`nlinarith`/`Nat.*`. Translating those variables to `R` admits non-integer counterexamples.

```coq
(* lean_workbook_plus_52597 *)  ORIG: (z : R) : z^2 + 2*z + 1 <= 2*10^6 -> z <= 1413.
                                 FIX : (z : Z) : ...   (* false over R at z = 1413.1; true over Z *)
(* lean_workbook_40096 *)       ORIG: (a b : R) : 20*(b-a) < 2 -> 20*(b-a) <> 1.
                                 FIX : (a b : nat) : ...  (* over R, a=0,b=1/20 breaks it *)
```
**Why unsolvable:** the real-valued statement has explicit counterexamples. **Fix:** bind the variables
to `Z`/`nat` (adjust scope/imports accordingly).

### A3. Nat truncated subtraction promoted to ℤ/ℝ — **6 + pending**
Lean `a - b` on ℕ is **truncated** (`= 0` when `b ≥ a`). Lifting the expression to `Z`/`R` gives real
subtraction, which changes the value and breaks the (often trivial) Lean witness.

```coq
(* lean_workbook_24778 — Lean n^3+n^2-2n-1 is nat; at n=1 it is 0, so p | 0 trivially *)
ORIG:  ... exists n, (Z.of_nat p | Z.of_nat n^3 + ... - 2*Z.of_nat n - 1).  (* Z: n=1 ⇒ -1, prime ∤ -1 *)
FIX :  ... exists n, Nat.divide p (n^3 + n^2 - 2*n - 1).                    (* nat truncated sub, faithful *)
```
**Why unsolvable:** the witness that proves the Lean (e.g. `n=1`) no longer works in ℤ. **Fix:** keep
the arithmetic in `nat`.

### A4. Integer division promoted to real division — part of the coercion family
Lean sums like `∑ k, 1/2^k` over ℕ are **integer division** (every term `= 0`), so the claim is trivial.
Translating to a real partial sum (`sum_f_R0`) yields the genuine geometric sum — a different theorem.

```coq
(* lean_workbook_16092 *)
ORIG:  sum_f_R0 (fun k => 1 / 2^(k+1)) (m-1) < INR m.   (* real 1/2+1/4+… — different claim *)
FIX :  nat_sum_to (fun k => 1 / 2^k) m < m.             (* nat div ⇒ every term 0, faithful *)
```
**Fix:** mirror the nat semantics (helper nat `Fixpoint` sum + integer `/`).

### A5. Operator / index slips — **6**
An operator or index was placed differently than in the Lean.

```coq
(* lean_workbook_26612 — the /2 belongs OUTSIDE the binomial *)
ORIG:  'C(p-1, (p-1)/2)   (* central binomial coefficient — large, nonzero *)
FIX :  ('C(p-1, p-1)) / 2 (* = 1/2 = 0 in nat; matches the trivial Lean *)
```
**Why unsolvable:** the mis-placed operator computes a completely different quantity, and at small primes
the Rocq residue is provably nonzero. **Fix:** match the Lean operator grouping exactly.

### A6. Quantifier structure / function order — **2 + pending**
The strength, order, or scope of quantifiers diverged from the Lean parse.

```coq
(* lean_workbook_20194 — Lean "∃ infinitely_many n" is just a dummy double-∃, NOT genuine infinitude *)
ORIG:  forall N, exists n, n >= N /\ d | a n.          (* strictly stronger: true infinitude *)
FIX :  exists (infinitely_many n : nat), d | a n.      (* plain ∃∃, faithful to Lean *)

(* lean_workbook_22583 — the <-> binds INSIDE the ∃ in Lean, not outside *)
ORIG:  (exists b, b<7 /\ P b) <-> Q.
FIX :  exists b, (b<7 /\ P b) <-> Q.
```
**Why unsolvable:** the Rocq states a strictly stronger (or just different) proposition than the source.
**Fix:** reproduce the Lean binder scoping; also covers pointwise-vs-scalar order on `Fin n -> R`.

> The remaining ~14 verified defects are miscellaneous semantic mismatches (wrong constant, a hypothesis
> dropped or strengthened, scope/notation) that each reduce to "the Rocq says something the Lean didn't."

---

## B. Faithful-but-unsolvable: the Lean source itself is broken — 192 verified

Here the translation is **correct** — the same defect exists in the Lean. The problem is "true" only
vacuously/trivially, so a *meaningful* proof is impossible. These are reported for a **keep-or-replace**
decision, not fixed (fixing would require changing the frozen statement, i.e. inventing a new problem).

### B1. Contradictory real hypotheses → vacuously true — **94 (largest single bucket overall)**
Hypotheses cannot be simultaneously satisfied, so anything follows. Typical: power-mean / AM-GM clashes.

```coq
(* lean_workbook_10016 — a+b+c=3 with a²+b²+c²=2 and a,b,c≥0 is impossible: (a+b+c)²/3 = 3 ≤ 2 is false *)
(a b c : R) (ha: 0<=a)(hb: 0<=b)(hc: 0<=c) (hab: a+b+c=3) (h: a^2+b^2+c^2=2) : <inequality>.
```
Also: `x²+y²+z²=1 ∧ xyz=1` (AM-GM forces `xyz ≤ 1/(3√3)`), Vieta data for a cubic with one real root
asserted of three reals, etc. **Verified** by deriving `False` from the hypotheses with `nra`/`lia`.

### B2. Other vacuous hypotheses — **65**
Contradictions not of the clean AM-GM shape: incompatible modular/divisibility constraints
(`21 | 10x-1` vs `7 | 4x-1`), recurrences whose boundary values violate a non-negativity constraint,
etc. Same mechanism, verified by an explicit `False` derivation.

### B3. False numeric hypothesis — **20**
A hypothesis is a literally false closed equality/inequality (`20 < 20`, `258 = 208`, sign-flipped
constants). The implication is vacuously true and the Lean proof closes via the contradiction.

### B4. Conclusion restates a hypothesis → trivially true — **11 (+17 "faithful_trivial")**
The goal is syntactically (or after `simp`) one of the hypotheses; the Lean proof is `exact h`.

```coq
(* lean_workbook_plus_80374 / lean_workbook_23897 — conclusion g x = … is exactly hypothesis h2 *)
```
**Why unsolvable as a *problem*:** there is nothing to prove; it carries no mathematical content.

### B5. Improper ε–δ / empty quantifier domain — **2**
Limit statements written so the witness set is empty (e.g. `δ=1` makes `Set.Ioo 1 1` empty), or the
`|x-1| < δ, x ≠ 1` guard is dropped. Vacuously satisfiable; not the intended analysis problem.

---

## Practical takeaways

1. **Coercion/division/exponent semantics are the dominant translation hazard** (A1+A4 ≈ 55 of 94 defects).
   Any Lean literal `a/b` or `x^(a/b)` with `b ∤ a` is **0 / collapses** under ℕ semantics — never
   translate it to `Rpower` or real `/` without checking. This is the single highest-yield rule.
2. **Watch the implicit domain of free variables.** A bare Lean statement proved by `omega`/`nlinarith`
   almost certainly lives in ℤ/ℕ; defaulting to `R` manufactures counterexamples (A2, A3).
3. **Mirror quantifier scope and operator grouping verbatim** (A5, A6) — small placement changes flip the
   proposition.
4. **A large share of "unprovable" statements are not our fault (B, 192 of 286 verified ≈ 67%).** The
   source dataset contains many vacuous/trivial items; faithfully translating them reproduces the defect.
   These need a *curation* decision (keep as-is / drop / replace), not a translation fix.

*Source data: `rocq/full/audit_fixes_pending.json` (83 applied fixes + 149 faithful-vacuous),
`rocq/full/runA_harvest/verify_partial.json` (60 newly verified). Resume state in `rocq/AUDIT_STATE.md`.*
