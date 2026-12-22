# Idea Critique Rubric

Used by the `idea-critic` agent in `/idea-formation`. For each
candidate idea, the critic must produce one rubric block. The rubric is anchored:
each score has an explicit description so the critic (and the user) can calibrate
across ideas instead of returning ambient mid-range scores.

The goal of this step is not to be polite. The goal is to kill ideas that
are second-order, mechanism-implausible, unidentifiable, or already done —
**before** the user pours weeks into them.

## Scoring Dimensions

### 1. First-Order Importance (1-10)

Does this question matter to a top-five finance reader, or is it a
second/third-order refinement of an already-saturated literature?

| Score | Anchor |
|------:|:-------|
| 9-10 | Reshapes how a core object (SDF, capital structure, cost of capital, asset pricing factor, market efficiency) is understood. |
| 7-8 | First-order on a recognized sub-field (e.g. green finance, household finance, intermediary asset pricing) with a clear stake. |
| 5-6 | A new clean angle on a known phenomenon. Interesting but not field-redefining. |
| 3-4 | Marginal refinement: a new sample, a new control variable, a new sub-period of an established result. |
| 1-2 | Pure replication or sub-set extension with no theoretical or empirical stake. |

Red anchor: "yet another paper about X in Chinese A-share market with no new mechanism" should score <= 4.

### 2. Mechanism Plausibility (1-10)

Is the proposed economic mechanism internally consistent and consistent with
standard finance theory (CCAPM, ICAPM, q-theory, agency, signaling,
information asymmetry, intermediary frictions, behavioral)? Are there
observationally-equivalent alternative mechanisms?

| Score | Anchor |
|------:|:-------|
| 9-10 | Mechanism is novel, derivable from primitives, and produces a sharp testable sign or magnitude that competitor mechanisms do not. |
| 7-8 | Mechanism is standard but applied to a new setting where its prediction is non-obvious. Alternatives are named and discussed. |
| 5-6 | Mechanism is plausible but generic ("information asymmetry", "agency cost") without sharp prediction. Many alternative stories fit the same fact. |
| 3-4 | Mechanism is hand-wavy or conflates correlation with causation. Sign is ambiguous. |
| 1-2 | Mechanism contradicts standard theory or is internally inconsistent. |

Always name at least one **observationally-equivalent alternative**. If none
exists, that itself is a red flag — the mechanism is probably under-specified.

### 3. Identification Feasibility (1-10)

Given typical data constraints (CSMAR, WRDS / CRSP / Compustat, TAQ, FRED,
hand-collected disclosures), can the causal effect actually be identified?

| Score | Anchor |
|------:|:-------|
| 9-10 | Clean quasi-experimental shock (policy reform, regulatory cutoff, natural experiment) with documented timing; data is available; identifying assumption is testable. |
| 7-8 | Plausible IV / DID / RDD with imperfect but defensible identifying assumption. Pre-trend / first-stage testable in the data. |
| 5-6 | Best feasible design is panel FE + controls. Identification rests on "selection on observables" assumption that may not hold. |
| 3-4 | Reverse causality and omitted variable bias dominate. No credible shock. |
| 1-2 | Unidentifiable as posed — would need data that does not exist. |

If the idea relies on a **specific shock**, name it and confirm timing.
If the idea relies on an **instrument**, name it and confirm both relevance
(first-stage) and exclusion (story).

### 4. Publishability Tier

Pick exactly one tier, calibrated against the **last 3 years** of comparable
papers in that tier. Do not return a numeric score for this dimension.

| Tier | Examples | Anchor |
|:-----|:---------|:-------|
| T5 | JF, JFE, RFS, JPE, QJE, AER, Econometrica | Top-five potential. Reshapes a literature or delivers a new economic object. |
| Field-Top | JFQA, MS (finance), RAPS, JAR, JAE, RFS-data | Strong field paper with sharp identification and clear contribution. |
| Field | JCF, JBF, JFM, JEDC, JFI, JBES | Solid contribution but contested novelty or weaker identification. |
| Below-Field | second-tier finance journals, conference proceedings | Marginal contribution; better as a chapter or a workshop draft than a journal submission. |
| CN-Top | 《经济研究》, 《管理世界》, 《金融研究》, 《经济学（季刊）》 | Use when paper-spec language is Chinese; calibrate against last 3 years of these venues. |

If a paper's "closest 5 prior papers" already includes 2+ T5 papers
publishing the same mechanism in the same setting, the tier ceiling drops
one rung automatically — say so explicitly.

### 5. Red Flags (free-form bullets)

Be adversarial. Look for, at minimum:

- **Already done**: same mechanism + same setting in a working paper or
  publication from the last 5 years. Name the paper.
- **Mechanism collision**: the predicted sign contradicts a well-replicated
  result in the literature.
- **Data not available**: the variable the paper needs (e.g. intraday
  insider trading log, individual investor holdings) is not in any standard
  database the user can access.
- **Policy already changed**: the regulatory regime the paper exploits has
  been revised, making the post-period uninterpretable.
- **Identification has been killed**: the shock the paper relies on has
  been shown to be confounded by another simultaneous policy (cite the
  paper that killed it).
- **Outcome variable is non-observable**: the paper measures something
  (e.g. "true firm value", "expected return") that the data cannot reveal.
- **Reverse causality dominates**: the proposed `x -> y` is dwarfed by an
  obvious `y -> x` channel that no instrument fixes.
- **Sample window cherry-picked**: the result only holds in a narrow
  window that does not match the mechanism's logic.
- **Standard-error layer mismatch**: clustering at firm but treatment
  varies at industry-year (Bertrand-Duflo-Mullainathan 2004 territory).
- **Outcome already saturated**: the dependent variable has been studied
  with every plausible regressor; marginal R² is exhausted.

Empty Red Flags is itself a yellow flag — the critic must list at least 2
plausible concerns, or explicitly state "no material red flags after
adversarial search" with a one-sentence justification.

## Required Output Format

The critic must return exactly this structure for **each** candidate idea, in
order, then a Final Recommendation block. No prose before or after.

```markdown
# Idea Critique
Round: idea-formation
Critic: Claude (independent context)

## Idea 1: <one-line title>

- **First-Order Importance**: X/10 — <one sentence justification>
- **Mechanism Plausibility**: X/10 — <one sentence; name one alternative mechanism>
- **Identification Feasibility**: X/10 — <one sentence; name shock/IV if any>
- **Publishability Tier**: <T5 | Field-Top | Field | Below-Field | CN-Top>
  — <one sentence comparing to the last 3 years of that tier>
- **Red Flags**:
  - <flag 1>
  - <flag 2>
  - <flag 3 if any>
- **Verdict (one line)**: <Proceed | Sharpen | Pivot | Kill>

## Idea 2: ...
(same structure)

## Idea 3: ...
(same structure)

## Final Recommendation

- **Strongest idea**: Idea N — <one sentence why>
- **Weakest idea**: Idea M — <one sentence why>
- **Cross-cutting concern** (if any): <e.g. "all three ideas share the
  same identification risk: the 2019 policy reform was confounded by the
  2018 trade war">
- **If user proceeds, must resolve first**: <1-3 concrete must-resolve items>
```

## Calibration Notes For The Critic

- A median candidate idea from a competent PhD student in finance scores
  roughly 5-6 on first-order importance and identification feasibility.
  Anchor the scale at that median; do not inflate.
- Do not return 7/10 by default. If you cannot justify a 7 with one
  concrete sentence, return 5 or 6.
- It is acceptable — sometimes necessary — to score all three ideas below
  5 and recommend the user go back to the drawing board.
- Cite specific papers (Author Year, journal) for red flags. "Some
  paper showed X" is not acceptable.
