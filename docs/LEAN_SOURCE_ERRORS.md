# Errors in the original Lean statements (lean_workbook)

*These are defects in the **source** Lean theorems — not translation artifacts. Our Rocq faithfully
mirrors the Lean; the Lean itself is unprovable-as-intended because it is **vacuously or trivially
true**. Each item below was independently **verified** by an Opus agent that compiled a Rocq proof of
the defect (deriving `False` from the hypotheses, or closing the goal with `exact h`).*

**Evidence base:** 192 verified source-defect statements (`audit_fixes_pending.json` faithful_vacuous +
`runA_harvest/verify_partial.json`). ~93% of them are "true" only because the hypotheses are
unsatisfiable or the goal restates a hypothesis. Verification of the newest flags is still in progress,
so totals are a lower bound; the ranking has been stable across every batch.

---

## TL;DR — the single most common error

> **The autoformalizer adds a hypothesis that isn't in the problem and that contradicts the real
> constraint — most often a spurious `a * b * c = 1` — making the statement vacuously true.**

`a * b * c = 1` appears as a hypothesis in **37** of the 192, and in **32** of those the natural-language
problem never mentions it. It is the clearest, most repeatable "the original Lean is wrong" signature in
the dataset. The second most common is the **`^(1/k)` rational-exponent collapse (34)**, where a literal
fractional exponent silently becomes `0`. Together these two account for **~37%** of all source defects.

| # | Original-Lean error | Verified count | Effect |
|---|---|---:|---|
| 1 | Spurious contradictory hypothesis (usually `a*b*c=1`) | 37 (32 not in NL) | vacuous |
| 2 | `^(1/k)` rational exponent collapses to `^0 = 1` | 34 | vacuous or trivial |
| 3 | Goal literally restates a hypothesis | ~24 | trivial |
| 4 | Contradictory recurrence / boundary data | 13 | vacuous |
| 5 | ℕ truncated subtraction / integer division | 27* | trivial or vacuous |
| 6 | A literally false numeric hypothesis is generated | several | vacuous |
| 7 | Operator-precedence mis-parse (`%`, `/`) | several | vacuous |
| 8 | Improper ε–δ (empty quantifier domain) | 2 | vacuous |

\*overlaps with #1–#2. The categories are not disjoint — many statements have two defects.

---

## 1. Spurious contradictory hypothesis — usually `a*b*c = 1` (37)

The problem is a clean inequality with one constraint (e.g. `a²+b²+c²=1`); the autoformalizer bolts on an
extra `a*b*c=1` that is **incompatible** with it. By AM-GM, `a²+b²+c²=1` with `a,b,c≥0` forces
`abc ≤ (1/3)^{3/2} < 1`, so no such `a,b,c` exist and the theorem is vacuous.

```lean
-- lean_workbook_51237   NL: "Let a,b,c>0 and a²+b²+c²=1. Prove 1 ≤ Σ a/(1+bc) ≤ √2"
theorem lean_workbook_51237 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (habc : a * b * c = 1)            -- ← NOT in the problem; contradicts a²+b²+c²=1
    (h : a^2 + b^2 + c^2 = 1) :
    1 ≤ a/(1+b*c) + b/(1+a*c) + c/(1+a*b) ∧ … ≤ Real.sqrt 2 := by sorry
```
*Verified:* from `0<a,b,c` and `a²+b²+c²=1`, `nra` proves `a,b,c<1`, hence `abc<1`, contradicting `abc=1`.

More of the same family:
```lean
-- lean_workbook_2486   NL: "a,b,c ≥ 0, Σa²=1 ⇒ Σ a/(1+bc) ≥ 1"   (no abc=1 in the problem)
… (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : … ≥ 1
-- lean_workbook_plus_14672   NL: "a,b,c,d ≥ 0, a³+b³+c³+d³=1 ⇒ …"   (abc=1 invented)
… (habc : a * b * c = 1) : a^3+b^3+c^3+d^3 = 1 → …    -- AM-GM ⇒ a³+b³+c³ ≥ 3abc = 3 > 1, impossible
```

## 2. `^(1/k)` rational-exponent collapse in the source (34)

The problem asks about a `k`-th root, written `x^(1/k)`. In Lean, with the exponent a **nat literal**,
`1/k` is nat division `= 0`, so `x^(1/k) = x^0 = 1`. This silently destroys the problem — either the
hypothesis becomes false (→ vacuous) or the goal becomes trivial.

```lean
-- lean_workbook_plus_23173   NL: "x=1 is the only solution of ∛(x+7) − ∛(2x−1) = ∛x"
theorem … (hx : (x + 7)^(1/3) - (2*x - 1)^(1/3) = x^(1/3)) : x = 1 := by sorry
--           every (·)^(1/3) = (·)^0 = 1, so hx becomes 1 − 1 = 1, i.e. 0 = 1  → vacuous hypothesis
```
```lean
-- lean_workbook_plus_26710   NL: "ⁿ√(a/(b+c)) + … ≥ 2  for n ≥ 2"
theorem … (n : ℕ) (hn : 2 ≤ n) : (a/(b+c))^(1/n) + (b/(c+a))^(1/n) + (c/(a+b))^(1/n) ≥ 2 := by sorry
--           for n ≥ 2, (1/n) = 0, so each term = 1 and the goal is 3 ≥ 2  → trivially true, content lost
```
*Verified:* `(1/3)%nat = 0` / `(1/n)%nat = 0` by `Nat.div_small`, then the hypothesis/goal collapses.

## 3. Goal literally restates a hypothesis (≈24)

The conclusion is syntactically one of the hypotheses; the Lean proof is `exact h`. Nothing to prove.

```lean
-- lean_workbook_23897   NL: "g(x) = g(1/x) for all x>0"
theorem … (h₁ : x > 0) (h₂ : g x = g (1/x)) : g x = g (1/x) := by sorry   -- goal IS h₂
```

## 4. Contradictory recurrence / boundary data (13)

A recurrence and an initial value are stated together but are mutually inconsistent.

```lean
-- lean_workbook_28753   NL: "u₁=2, u_{n+1}=3u_n+4 ⇒ u_n = 4·3^{n-1} − 2"
theorem … (h₁ : u 1 = 2) (h₂ : ∀ n, u (n+1) = 3 * u n + 4) : u n = 4 * 3^(n-1) - 2 := by sorry
--           h₂ at n=0 forces u 1 = 3·u 0 + 4 ≥ 4, contradicting h₁ : u 1 = 2  → vacuous
```

## 5. ℕ truncated subtraction / integer division (27, overlapping)

Variables are typed `ℕ`, so `a - b = 0` when `b > a` and `a / b = 0` when `a < b`. Hypotheses and goals
built from these collapse to `0` regardless of the intended (real/rational) content.

```lean
-- lean_workbook_plus_18678   NL: "a<b, m<n, a−b=m−n, a+b≥m+n ⇒ a/b ≥ m/n"  (all ℕ)
theorem … (a b m n : ℕ) (h₁ : a < b ∧ m < n) (h₂ : a - b = m - n) (h₃ : a + b ≥ m + n) :
    a / b ≥ m / n := by sorry
--           a<b ⇒ a/b = 0 and m<n ⇒ m/n = 0, so the goal is 0 ≥ 0; h₂,h₃ unused  → trivial
```

## 6. A literally false numeric hypothesis is generated (several)

The autoformalizer emits boilerplate bound hypotheses, one of which is false.

```lean
-- lean_workbook_20367   NL: "Find the sum 15+16+17+18+19+20."
theorem … (h₁ : 15 < 20) … (h₆ : 20 < 20) : 15+16+17+18+19+20 = 105 := by sorry
--           h₆ : 20 < 20 is false  → the whole implication is vacuously true
```

## 7. Operator-precedence mis-parse (several)

`%` / `mod` and `/` bind tighter than `+`, so a "divides / is-a-multiple-of" condition parses wrongly.

```lean
-- lean_workbook_27522   NL: "(b²+ab+1) | (a²+ab+1) ⇒ a = b"
theorem … (hab : a^2 + a * b + 1 % (b^2 + a * b + 1) = 0) : a = b := by sorry
--           parses as a² + a·b + (1 mod (b²+ab+1)) = 0, NOT divisibility; false for a,b>0 → vacuous
```

## 8. Improper ε–δ — empty quantifier domain (2)

Limit statements are written so the witness set is empty (or the `|x−c|<δ, x≠c` guard is dropped).

```lean
-- lean_workbook_25779   NL: "lim_{x→1} (x³−1)/(x−1) = 3"
theorem … : ∀ ε>0, ∃ δ>0, ∀ x, x ∈ Set.Ioo 1 δ → |(x³−1)/(x−1) − 3| < ε := by sorry
--           pick δ=1 ⇒ Set.Ioo 1 1 is empty ⇒ the ∀x premise is never met  → vacuous
```

---

## Root cause and recommendation

Almost all of these trace to **autoformalization artifacts**, not to mathematics:

- **Hallucinated normalizing hypotheses** (`a*b*c=1`) — #1, the biggest single source of bad problems.
- **ℕ-vs-ℝ semantics on literals** — `1/k`, `a-b`, `a/b` collapse under nat division/truncation (#2, #5).
- **Generated boilerplate that is false or redundant** (#6) and **precedence mistakes** (#7).
- **Degenerate quantifier setups** (#3, #4, #8).

**Recommendation for curation:** these 192 are not fixable by re-translating (the Rocq is already
faithful) — they require a source decision. Two cheap, high-yield automated screens would catch the bulk:
1. **Flag any hypothesis like `x*y*z = 1` (or `=k`) whose variables/constraint make it incompatible**, or
   simply any product-`=1` hypothesis absent from the NL — catches 32+ outright.
2. **Flag any `^(1/k)` / `(1/k)*` literal over ℕ** — catches 34+; these are also exactly the translation
   hazard A1/A4 in `AUDIT_ERROR_TAXONOMY.md`, so one rule serves both sides.

*Companion doc: `rocq/AUDIT_ERROR_TAXONOMY.md` (covers translation defects too).*
