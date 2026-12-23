# Implementation failure modes in LLM-assisted analysis

Version 1.0 · Derived from an audit of the author's own published analysis

This document is the evidence base for the checks in
[`src/analysis_integrity/`](../src/analysis_integrity). Each failure mode below
was observed in a single real project, and each is paired with the executable
check that would have caught it.

## 1. Why a separate taxonomy

Most recorded pipeline failures are of a kind that **stops when it breaks**: a
hash mismatch, an identifier that resolves to nothing, a parse error. Execution
fails, so the defect is detected.

This taxonomy covers a different kind: defects that **break without stopping**.

```
The name is correct        -> "BCa bootstrap", "negative control", "NBD fit"
Execution succeeds         -> no error, exit code 0
The output is numeric      -> 0.015863, r=0.627, R2=-7e-06
The range looks plausible  -> correlations within [-1,1], intervals narrow
Downstream works           -> figures render, tables fill, reports generate
```

And the content is different from what the name says.

This property is not specific to LLM assistance, but under LLM assistance its
probability of occurring rises and its probability of being detected falls, for
three reasons.

1. **Generation is fast.** Code accumulates faster than a human reads it.
2. **Naming is correct.** A model emits the correct name for a statistical
   method, so a function called `bca_bootstrap()` guarantees nothing about what
   the function does.
3. **Plausibility is high.** Output looks right, so the usual sanity checks on
   values pass.

## 2. The ten failure modes

Each entry gives the mechanism, what the output looked like, the executable
signature, and the guard.

---

### FM-01 — Method label diverging from implementation

**Mechanism.** Function names, variable names and documentation carry the
correct name of a statistical method, while the implementation does not satisfy
that method's definition. A name is a claim about the specification, not
evidence about the code.

**Incident.** A procedure described as a BCa (bias-corrected and accelerated)
bootstrap performed percentile resampling of off-diagonal matrix cells. Neither
the bias correction nor the acceleration term was computed. The resampling unit
was the matrix cell rather than the primary sampling unit.

**How it looked.** Five thousand iterations ran and produced the interval
[0.014792, 0.016928]. The width was plausible, it contained the point estimate
0.015863, and the log recorded the method as BCa.

**Signature.**

- For any function named after a method, confirm by name that the method's
  defining components exist in the code: `z0` and `a` for BCa, an actual label
  permutation for a permutation test, cluster identifiers passed through for a
  cluster-robust standard error.
- Confirm that the resampling or permutation unit is the primary sampling unit.
- Confirm that whatever writes the method name into the log is tied to a
  verification of the implementation.

**Guard.** Assign a method name only *after* the implementation has been
verified. Until then use a claim-free name such as `resample_v1` or
`interval_method_a`. A name applied early becomes a substitute for verification.

**Check.** None. This is the one failure mode in this taxonomy that code cannot
detect, because the defect is a mismatch between an implementation and a claim
that exists only in natural language. It is a human review item, and
[`spec/04-llm-boundary.md`](../spec/04-llm-boundary.md) treats it as
non-delegable for that reason.

---

### FM-02 — Divergent parallel implementations

**Mechanism.** The same quantity is implemented twice, once on the point-estimate
path and once on the uncertainty path, and the two definitions drift apart.
Reading either path alone reveals nothing.

**Incident.** A bootstrap interval of [0.275, 0.462] did not contain its point
estimate of 0.627. Two causes: the bootstrap path used a different denominator
than the point-estimate path, and the resample with replacement was collapsed to
set membership before recomputation, so a unit drawn multiple times still
carried weight one.

**How it looked.** Both paths terminated normally and both returned values in a
plausible range. Neither 0.627 nor [0.275, 0.462] is anomalous on its own.

**Signature.**

- Do the point estimate and the interval call the same function? If they are
  separate implementations, that alone is a warning.
- Does the interval contain the point estimate? This is the cheapest and
  strongest check available.
- In the degenerate case B=1, does the bootstrap path reproduce the point
  estimate?
- Is `set()`, `unique()` or `drop_duplicates()` applied after resampling with
  replacement?

**Guard.** Assert that the interval contains the point estimate. It is one line
and it would have stopped this defect before publication.

**Check.** [`assert_interval_contains_point`](../src/analysis_integrity/intervals.py)

---

### FM-03 — Reversed time direction

**Mechanism.** The sign of a lag, lead, shift or diff is the opposite of what was
intended. The variable name records the intent, so the code reads as correct.

**Incident.** In a quarterly analysis, a shifted variable named for the next
period actually held the previous one. A regression described as predicting
period t+1 from period t was in fact predicting t-1 from t.

**How it looked.** Coefficients and R-squared were produced as usual.
Autocorrelation in a time series is close to symmetric, so the reversed
direction fits about as well as the intended one. The values cannot distinguish
the two.

**Signature.**

- Hand-check the sign of the shift on two rows of real data.
- Confirm that the `t`, `t+1`, `t-1` in variable names correspond to the
  implementation's indexing.
- Assert that the predictor observation date precedes the target observation
  date.
- Deliberately leak future information and confirm that performance improves. If
  it does not, the time axis is not doing anything.

**Guard.** Carry time indices in date columns rather than in variable names, and
place the ordering assertion immediately before estimation.

**Check.** [`assert_temporal_order`](../src/analysis_integrity/temporal.py)

---

### FM-04 — Outcome-derived grouping

**Mechanism.** Strata, quantiles or cohorts are assigned from information
observed in the same window as the dependent variable. The group and the outcome
are then structurally coupled, so part of the between-group difference arises
mechanically.

**Incident.** Purchase-volume quartiles were recomputed within each quarter
rather than from a fixed prior window. The R-squared of 0.472 in the
highest-volume quartile could therefore be produced by that group's larger
variance and persistence alone, as could the monotone rise across quartiles.

**How it looked.** A clean monotone pattern. It looks like a finding, which is
precisely why it attracts little scrutiny.

**Signature.**

- Does the observation window of the assignment variable overlap the outcome
  window?
- If the assignment is moved to a fixed prior window, does the pattern survive?
- Do group sizes and variances differ substantially between groups?

**Guard.** Hold the cohort-definition window and the outcome-observation window
as two explicit variables, and embed a check that forbids overlap.

**Check.** [`assert_grouping_precedes_outcome`](../src/analysis_integrity/grouping.py)

---

### FM-05 — Configuration schema drift

**Mechanism.** The nesting of a configuration file and the nesting assumed by the
parser disagree. The parser raises nothing: it interprets the outermost level as
the category level and continues.

**Incident, twice over.**

1. A configuration was nested as language, then dimension, then terms; the parser
   assumed dimension, then language, then terms. One language code was recorded
   as the sole category, and the five configured dimensions were never measured.
   The comparison across 27 languages never ran; one language was retained.
2. The parser passed product identifiers into a normalisation dictionary keyed by
   brand name. The retained "brands" were product identifiers.

**How it looked.** An aggregate output of 256 rows was produced, covering 58
identifiers, yielding a correlation of -0.280. A published claim about language
bias across 27 languages was built on that output.

**Signature.**

- Print the top-level key set of the configuration and compare it against the
  expected category names.
- After parsing, count the categories, languages and dimensions that were
  actually processed, and log the counts.
- Assert that the observed count equals the expected count. If 27 languages are
  expected, check for 27 after parsing.
- Confirm that the parser is not silently ignoring keys absent from the schema.

**Guard.** Define the configuration schema as code and validate the structure at
load time. Always log the number of dimensions, languages and categories
processed. A single logged line reading `languages_retained: 1` would have
stopped this before publication.

**Check.** [`assert_processed_categories`](../src/analysis_integrity/schema.py)

---

### FM-06 — Evaluation detached from fit

**Mechanism.** Fitting and evaluation are implemented on separate paths, and the
evaluation path never consumes the fitted model. Fitting is performed correctly,
so parameters are produced.

**Incident.** Parameter estimation for a count model ran. The evaluation path
predicted the sample mean for every user. The reported R-squared of about
-7e-06 therefore evaluated a constant-mean predictor, not the fitted
distribution.

In the earlier published version this number was cited as evidence that the
model fitted poorly. It was not evidence of poor fit; it was evidence that no
evaluation had taken place.

**How it looked.** Parameters were produced. An R-squared was produced. Because
the value was near zero, "poor fit" was the natural reading.

**Signature.**

- Does `evaluate()` take the return value of `fit()` as an argument?
- Is the variance of the prediction vector non-zero? This detects a constant
  predictor immediately.
- When the parameters change, does the metric change? If not, the evaluation is
  not using the fit.
- On a known good-fit case, does the metric come out as high as expected?

**Guard.** Assert the dispersion of the prediction vector, and test the metric's
sensitivity to a parameter perturbation once.

**Checks.** [`assert_predictions_vary`](../src/analysis_integrity/predictions.py),
[`assert_evaluation_uses_fit`](../src/analysis_integrity/predictions.py)

---

### FM-07 — Forced symmetrisation of an asymmetric quantity

**Mechanism.** A directional quantity is stored in a symmetric container — a
matrix, a graph — and symmetrised by copying one direction into the other.

**Incident.** A conditional duplication rate P(B|A) is inherently asymmetric,
since P(A|B) does not equal P(B|A). The implementation copied the upper triangle
into the lower one. Half the matrix was therefore a duplicate rather than a
measurement, and the weighted mean absolute deviation of 0.015863 computed from
it was not a summary of independent observations.

**How it looked.** Symmetric matrices look correct. The heatmap rendered
cleanly.

**Signature.**

- Where a symmetric matrix is constructed, are both directions computed
  independently?
- Is the correlation between `M[i,j]` and `M[j,i]` exactly 1.0? If so, one is a
  copy.
- Has the underlying quantity been confirmed to be mathematically symmetric?

**Guard.** Keep asymmetric quantities asymmetric. If symmetrisation is required,
choose an explicit operation — mean, minimum, geometric mean — and record the
choice. Copying is not symmetrisation.

**Check.** [`assert_not_mirror_copy`](../src/analysis_integrity/symmetry.py)

---

### FM-08 — Aggregation-order error changing the meaning of a weight

**Mechanism.** Weights or counts are computed *after* the data have been
collapsed. The variable keeps the name of the original quantity while its content
becomes a different one.

**Incident.** Weights described as purchase counts were tallied after the data
had been collapsed to one row per user-label pair. They were therefore retained
buyer counts. The weighting applied to the weighted mean absolute deviation was
not the weighting that had been intended.

**How it looked.** A weighted statistic was computed and returned a value close
to its unweighted counterpart, 0.015863 against 0.015143. Being close, it was not
questioned.

**Signature.**

- Does the line computing the weights sit before or after
  `drop_duplicates` / `groupby.first` / `pivot`?
- Does the weight total match the population total it is supposed to represent?
- Is the difference between the weighted and unweighted results in the expected
  direction and of the expected magnitude?

**Guard.** Reconcile the weight total against an independently computed
population total. If total purchase count is intended, check
`weights.sum() == raw_transactions`.

**Check.** [`assert_weight_total`](../src/analysis_integrity/weights.py)

---

### FM-09 — Negative control invalidated upstream

**Mechanism.** A negative control — a shuffle test, a placebo — is applied after
the structure that makes it meaningful has already been destroyed upstream. The
control runs and passes, but it is structurally incapable of failing.

**Incident.** A weekly shuffle test was applied after each user-label pair had
been collapsed to a single row. With no duplicate weeks left, shuffling weeks
changed nothing. That negative control passes on any data whatsoever. The
recorded control statistic was 0.015629 against a gate of 0.05, logged as met.

**How it looked.** The control passed. The log recorded
`negative_control: PASS`. This is worse than having no control, because it
supplies a guarantee that does not exist.

**Signature.**

- Applied to data known to violate it, does the control fail? This is the
  essential test.
- Applied to clean data, does the control pass? A control that raises on every
  input also "fails on corrupted data".
- At the point of application, does the shuffled variable still carry variation?
  Shuffling a constant column is meaningless.
- At which pipeline stage is the control applied?
- What fraction of control runs pass? A rate of 100% is a warning.

**Guard.** Adopt no negative control until it has been shown to fail on
deliberately corrupted data and to pass on clean data. A control that only
passes is not a control, and neither is one that only fails.

**Check.** [`assert_control_fails_on_corrupted`](../src/analysis_integrity/controls.py)

---

### FM-10 — Semantic drift of a variable name

**Mechanism.** A variable holds a quantity other than the construct its name
denotes. The meaning changes somewhere in the pipeline and only the name
survives.

**Incident.** A variable named for buyer penetration in fact held the total
review count per product identifier. The reported correlation of -0.280 was
therefore not a relationship involving penetration at all.

**How it looked.** A correlation coefficient was produced, within a plausible
range. Only the interpretation was wrong.

**Signature.**

- For each principal variable, are the range, unit and scale consistent with the
  construct? Assert `penetration` in [0, 1]; assert `frequency` at least 1.
- Is there a table mapping every variable name to a construct definition,
  one to one?
- Are descriptive statistics of intermediate outputs logged?

**Guard.** Put range assertions on principal constructs inside the
implementation. `penetration in [0, 1]` is one line and catches much of this
failure mode.

**Check.** [`assert_in_range`](../src/analysis_integrity/ranges.py)

---

## 3. Cross-cutting observations

### 3.1 None of the ten produced a runtime error

Every one terminated normally, returned values in a plausible range, and
generated correct-looking downstream figures and tables. **"It ran" is no
evidence at all for "it is correct."**

### 3.2 Most signatures are one to three lines

- Does the interval contain the point estimate (FM-02)?
- Is the prediction variance non-zero (FM-06)?
- Does the processed language count match the expectation (FM-05)?
- Is penetration within [0, 1] (FM-10)?
- Does the weight total match the population total (FM-08)?

The cost is negligible and the effect is decisive. Not one of them had been
implemented.

The reason is structural: these checks are **tedious to write, and nothing
happens if you skip them**. A model does not write them unless instructed to. A
human does not doubt something that runs.

### 3.3 Detection came ten months later, from outside

The defects were not detected internally. Controls, tests and review had all
passed.

What triggered detection was an external remark about the *packaging* of the
output, not about its scientific content. Opening the original code to fix the
packaging is what surfaced the errors.

The generalisation worth drawing is narrow: **without external contact, errors
in this kind of work are preserved.** Production speed rises; error-detection
speed does not.

### 3.4 Errors concentrate downstream

| Pipeline stage | Failure modes |
|---|---|
| Feature construction | FM-05, FM-07, FM-08, FM-10 |
| Estimation | FM-03, FM-04, FM-06 |
| Uncertainty quantification | FM-01, FM-02 |
| Controls | FM-09 |

The heaviest errors sit in uncertainty quantification and controls — the layers
least often verified, and the layers whose job is verification. An error in
preprocessing is noticed downstream. An error in a control is noticed by no one.

## 4. Conditions of reuse

This taxonomy is extracted from a **single case**. Its limits follow.

- **n = 1.** The ten failure modes are not an exhaustive classification. They are
  an enumeration of what actually occurred in one project.
- **Domain specificity.** Part of the material comes from the context of a
  marketing-science replication — symmetric matrices, quantile strata,
  multilingual dictionaries.
- **No counterfactual.** No equivalent project without LLM assistance exists, so
  whether these defects are specific to LLM assistance is undetermined. Errors of
  the same kind occur in analysis done by humans alone.

**The claim of this taxonomy is therefore not "LLMs cause these errors." It is:
"when production speed rises under LLM assistance, these errors are not caught at
runtime, look plausible downstream, and are preserved unless something external
makes contact."**

Frequency and distribution should be re-evaluated once a second and third case
have accumulated.

## 5. Source

- **Primary material.** EBM-2025, a public-data replication audit, version 0.1
  published September 2025 and version 0.2 published July 2026, in which five of
  six published claims were withdrawn following an audit of the original code and
  logs. Published at
  <https://www.visageaiconsulting.com/en/whitepaper/ebm-2025>.
- **What was audited.** The analysis scripts and logs of that project, run
  against four archived public retail datasets.
- **Withdrawn claims.** A top-decile split that did not exist in the script; an
  R-squared of 0.472 presented as a response to an additional contact, in a
  regression containing no treatment variable; a rise in category-entry-point
  coverage from 38% to 52% with no before/after comparison in the archived
  output; detection of language bias across 27 languages in a run that retained
  one language; and poor model fit inferred from an evaluation of a constant-mean
  predictor.
- **Retained claim.** That the weighted duplication statistic did not clear its
  pre-set gate, and that the simplified unweighted statistic was not substituted
  to manufacture a pass.

**This taxonomy is a self-audit of the author's own published work.** No
third-party or client material is used in it. The last point above is why the
audit was possible at all: the discipline of retaining an unfavourable result was
already in place. Had the result been protected instead, the audit would have
found nothing.
