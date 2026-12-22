# Econometric Specification Checklist

Used by `/data-pipeline` (before saving any regression script) and by
Review C (when auditing the empirical execution). Both steps must answer
every item; an unanswered item is itself a finding.

The single most common spec bug we have seen in this loop is **a DID that
reports only the interaction coefficient on `Treat × Post` without
including `Treat`, `Post`, or both unit and time fixed effects**. That is
a violation of the marginality principle, not a stylistic choice. This
checklist exists to make that and similar bugs impossible to miss.

---

## 1. Marginality Principle (mandatory)

> If a model contains a product term, it must also contain every
> lower-order term composed of any subset of its variables, *unless* the
> omitted lower-order term is collinear with an included fixed effect.

| Form of interaction | Lower-order terms required (unless absorbed by FE) |
|---|---|
| `y ~ x1*x2` | `x1`, `x2` |
| `y ~ Treat*Post` (DID) | `Treat`, `Post` (OR unit FE absorbs `Treat`, time FE absorbs `Post`) |
| `y ~ D*T*G` (DDD) | `D`, `T`, `G`, `D*T`, `D*G`, `T*G` (7 terms total before triple) |
| `y ~ x + x^2` | `x` (always include the linear term) |
| `y ~ log(x) + x` (Box-Tidwell type) | both terms must be present if both interact elsewhere |

**Required action in the script**: at the top of every regression block,
write a comment that lists the interaction term and explicitly states
which lower-order terms are present and which are absorbed by which FE.

Example (good):

```python
# Spec: y = b3*Treat*Post + firm_FE + year_FE + e
# Marginality: Treat never changes within a firm, so firm_FE absorbs it.
# Post is common to all firms in a year, so year_FE absorbs it. Neither has a
# separate coefficient, and the b3 estimate is the DID effect.
# (With only firm FE, Post must stay in; with only year FE, Treat must stay in.)
reg = smf.ols("y ~ Treat:Post + C(firm) + C(year)", data=df).fit(
    cov_type="cluster", cov_kwds={"groups": df["firm"]}
)
```

Example (bug — the one the user hit):

```python
# WRONG: only the interaction is in the spec
reg = smf.ols("y ~ TreatPost", data=df).fit()
# Where TreatPost = Treat * Post and Treat, Post are not in the regressors.
# This biases the interaction coefficient because it now absorbs the level
# differences between treatment and control AND between pre and post.
```

Why this matters: the coefficient on `Treat*Post` is the DID estimate
**only when** `Treat` and `Post` (or their FE equivalents) are partialled
out. Drop them and you are estimating a mixture of three different
things.

---

## 2. Fixed Effects And Absorption

- For panel data, default is **two-way FE** (unit + time). If you use
  only one-way, the script comment must say why.
- Do not stack collinear FE (e.g. firm FE + firm-industry indicator). The
  software will silently drop columns and the SEs will be wrong.
- Do not control for a variable that is a function of the outcome
  (post-treatment control) — it biases the treatment effect.
- If `Treat` is firm-level and you add firm FE, `Treat` drops by design.
  State this. Do not silently let the software omit it.

---

## 3. DID / Event-Study Hygiene

- **Parallel trends**: produce an event-time plot with pre-period
  coefficients and 95% CIs. F-test for joint zero on pre-period
  coefficients.
- **Staggered treatment**: if treatment timing varies across units, a
  plain TWFE DID is biased (Goodman-Bacon 2021; de Chaisemartin &
  D'Haultfœuille 2020; Sun & Abraham 2021). Use one of:
  - Callaway & Sant'Anna (2021) `csdid`
  - Sun & Abraham (2021) interaction-weighted estimator
  - Borusyak, Jaravel, Spiess (2024) imputation estimator
- **Anticipation**: include 2-4 pre-period event-time dummies; if any are
  significant, the implicit "treatment starts at t=0" assumption is dead.
- **Effective control**: confirm at least one untreated unit exists
  throughout the event window. "Never-treated" or "not-yet-treated" must
  be explicit.

---

## 4. Standard Errors And Inference

- **Cluster at the level of treatment assignment** (Bertrand, Duflo,
  Mullainathan 2004). If the treatment is at the industry-year level, you
  cluster at industry, not at firm.
- **Two-way clustering** (Cameron, Gelbach, Miller 2011 / Petersen 2009)
  when shocks are correlated along two non-nested dimensions (e.g. firm
  and year in asset-pricing panels).
- **HAC / Newey-West** for time-series regressions; lag = floor(4*(T/100)^(2/9))
  is a standard default but justify the choice.
- **Wild cluster bootstrap** (Cameron-Gelbach-Miller 2008) when the
  number of clusters is small (< 30).
- **Standard-error layer mismatch is a confirmed bug**, not a robustness
  preference — Review C must call it out.

---

## 5. Instrumental Variables

- **First-stage F** ≥ 10 (Staiger-Stock) is a *minimum*; for credible
  inference use the Olea-Pflueger effective F or weak-IV-robust SE
  (Anderson-Rubin, conditional likelihood ratio).
- **Exclusion restriction** must be argued in prose, not assumed.
- **Overidentification (Hansen J)** when multiple instruments — report it,
  do not bury it.
- **First-stage table** must be in the paper, not the appendix, when the
  paper's main result is the 2SLS estimate.

---

## 6. RDD / Matching / Synthetic Control

- **RDD**: report bandwidth, kernel, McCrary 2008 manipulation test, and
  the running-variable density plot. Show donut and placebo cutoffs.
- **Matching (PSM, CEM, etc.)**: balance table before/after, common
  support figure, sensitivity to caliper.
- **Synthetic control**: pre-period RMSPE, placebo permutations, leave-one-out.

---

## 7. Sample Construction

- **Look-ahead bias** (asset pricing): a portfolio formed at month-end
  must use only information available at month-end — earnings reported
  on day t+1 cannot enter the t-month signal.
- **Survivorship**: include delisted firms unless the question explicitly
  conditions on survival.
- **Sample period justification**: the start/end must follow from the
  mechanism or data availability, not from the t-statistic.
- **Winsorization**: 1st/99th percentile by default. State the level and
  apply consistently across columns of the same table.
- **Missing data**: drop, impute, or zero — pick one rule per variable
  and state it. Listwise deletion with > 20% missing is itself a finding.

---

## 8. Variable Construction

- **Log of zero or negative**: `log(1+x)` is not a fix for negative `x`.
  Use inverse hyperbolic sine, or document the censoring.
- **Lag alignment**: if `y_t` is the outcome and `x_{t-1}` is the
  regressor, the merge must literally shift; do not rely on column names.
- **Currency / unit consistency**: a regression that mixes USD and CNY
  variables without conversion is a confirmed bug.
- **Returns**: simple vs log returns matters for aggregation horizon.
- **Continuous vs binary**: do not silently bin a continuous treatment
  unless the paper says so; if you do, report sensitivity to thresholds.

---

## 9. Multiple Testing And P-Hacking Smell

- If the paper runs many specifications or tests many heterogeneity cuts,
  declare the count and apply Bonferroni or FDR (Benjamini-Hochberg) where
  appropriate.
- Headline coefficient must be stable across reasonable alternative
  specifications. Instability is a finding, not a robustness "win".
- Selective reporting of time windows or sample cuts is a red flag —
  Review C must explicitly check.
- Compare the paper with `logs/spec-log.md`: the number of attempts, failed
  versions, and changes in the main specification must be disclosed.
- If `Main Specification` in `paper-spec.md` is locked, the main table must
  match it, every required robustness check must appear, and each deviation
  must be recorded and explained in the paper.

---

## 10. Reproducibility

- Every number in a table must come from a script in `code/` that runs
  end-to-end from raw data in `data/` or `{Asset Root}/`.
- No hand-edited cells in `.tex` tables.
- Random seeds are set when the procedure is stochastic (bootstrap,
  permutation, synthetic control).
- Output filenames in `output/` map 1-to-1 to table/figure numbers in
  the manuscript.

---

## Required Output From `/data-pipeline` Spec Check

For each regression script generated or modified, append a block to
`logs/spec-check.md`:

```markdown
## <script_path>.py  (Round N)

- Equation:
- Interaction term(s): <list>
- Lower-order terms present: <list> | absorbed by: <which FE>
- FE structure:
- Cluster level:
- Identification source:
- Marginality OK?: yes | no | absorbed (explain)
- DID staggered?: yes (estimator: ...) | no | n/a
- Other checklist items reviewed: <numbered list of 1-10 items confirmed>
- Open concerns:
```

## Required Output From Review C Spec Audit

Review C's `## Code And Data Audit` block must explicitly contain a
`Specification marginality` line. If no marginality
violations are found, that line must say "verified clean" and cite
the file:line where the interaction term is included alongside its
lower-order terms or FE absorptions. Silence is not acceptable.
