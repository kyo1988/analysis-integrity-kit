# 04 — The boundary of delegation

## Purpose

A language model is useful across most of an engagement. There is a set of
decisions it is not given, and this document enumerates them and says why.

The reason is not that models are unreliable in general. It is narrower and
sharper than that: **for this particular set of decisions, a wrong answer
produces output that is indistinguishable from a right one.** No error is
raised, the values stay in range, the figures render, and the downstream report
reads normally. Where a mistake announces itself, delegate freely. Where it does
not, a person decides and signs.

## The evidence

This boundary is not drawn from a general principle about automation. It is drawn
from an audit of the author's own published analysis, documented in
[docs/failure-modes.md](../docs/failure-modes.md). Two of the ten failure modes
recorded there are the direct argument for this document.

**FM-01, method label diverging from implementation.** A procedure named for a
BCa bootstrap performed percentile resampling of matrix cells, computing neither
the bias correction nor the acceleration term, and resampling a unit that was not
the primary sampling unit. Five thousand iterations ran. The interval it produced
was plausibly narrow and contained its point estimate. The log recorded the
method name. Nothing anywhere in the output disagreed with the label.

**FM-06, evaluation detached from fit.** Parameters for a count model were
estimated correctly, while the evaluation path scored a constant-mean predictor.
The resulting near-zero goodness-of-fit was published as evidence that the model
fitted the data poorly. It was evidence that no evaluation had been performed.

Both survived ten months of being publicly available. Both were found only when
the original code was reopened for an unrelated reason. Both are, in form,
exactly what a fluent and incorrect answer looks like: right name, running code,
plausible number.

Five of six published claims were withdrawn as a result. That is the cost this
document is priced against.

## Not delegated

Each item below is decided by a person, recorded in writing, and dated. A model
may assist by drafting, listing candidates, or explaining trade-offs — the
decision and the accountability do not move.

**1. Correctness of the point-in-time contract.** When a value first became
readable is a fact about a source system. It is not inferable from the data, and
a confident wrong answer produces a pipeline that trains on the future and
reports excellent performance. See [01-pit-contract.md](01-pit-contract.md).

**2. Correctness of an as-of join.** A join can be valid, complete, error-free
and still attach values that were not knowable at the time. The output of a
correct join and an incorrect one differ in no visible way.

**3. Correctness of the split.** Which periods carry which role, and which have
been spent. A model cannot know what has already been looked at, and a period
described as untouched is either untouched or it is not — the data does not
record which. See [02-split-declaration.md](02-split-declaration.md).

**4. Definition of the evaluation metric.** Aggregation order, treatment of
zeros and negatives, weighting, the denominator. Every variant produces a number
in the same range under the same name, and the choice between them frequently
exceeds the difference between the models being compared. FM-08 in the failure
modes document is a weighting whose meaning changed without its name changing.

**5. Eligibility of a feature.** Whether a field may be used at all: whether it
is available at prediction time, whether the contract permits its use, whether it
encodes something the client must not act on. This is partly a legal and
contractual judgement, and it is not delegated for that reason as well.

**6. Selection of the model path.** Which family of approaches the engagement
commits to. This decision spends most of the remaining budget, is expensive to
reverse, and depends on operational and contractual facts that are not in the
repository. See [05-stop-conditions.md](05-stop-conditions.md).

**7. Reconstruction of a benchmark.** When an incumbent process or a previously
reported number has to be reproduced for comparison, the reconstruction defines
what "improvement" means for the whole engagement. A plausible reconstruction
that is subtly not the incumbent's method makes every subsequent comparison
meaningless while leaving every number well-formed. This is FM-01 at the scale of
the engagement.

## Delegated, with review

Everything else, in practice: drafting and refactoring code, writing tests,
exploratory analysis, plotting, documentation, summarising literature,
translating an intent into an implementation, and — usefully — arguing against a
choice already made. Review scales with how loudly a mistake would announce
itself.

Two practices are worth keeping regardless of the task:

- **Name after verification, not before.** Do not let a method name reach a
  function, a log line or an output until the implementation has been checked
  against the method's definition. A name applied early becomes a substitute for
  the check. This is FM-01's guard, and it costs nothing.
- **Assert what would be silent.** The nine checks in
  [`src/analysis_integrity/`](../src/analysis_integrity) exist because
  model-generated code will not write them unless asked. Ask.

## Inside the client environment

The restriction here is tighter than the one above, and it applies to any use of
a model against a system the practitioner does not own.

**Only narrow unified diffs against files already in scope.** Concretely:

- The file being changed is already part of the scoped delivery
  ([06-delivery-scope.md](06-delivery-scope.md)). No new files, no changes to
  files outside the scope.
- The output is a unified diff against the current contents of that file.
  Not a rewritten file, not a described change.
- The diff is read in full before it is applied. If it is too large to read, it
  is too large to apply — split it.
- No client data, no extracts, no real values, no credentials, and no
  identifying environment detail leave the environment as part of the prompt.
- Every applied diff is recorded: the file, the reason, the date. The record is
  part of the handover.

Anything larger than a narrow diff — a new module, a restructuring, a change of
approach — is done outside the client environment, in the generated layer, and
arrives through the normal delivery route.

## Recording an exception

If one of the seven non-delegated decisions is, in practice, taken from a model's
suggestion, that is not forbidden — it is a decision that has to be written down
as such: what was suggested, what was checked, what was accepted, and by whom.
The failure recorded in the source audit was not that a model wrote something
wrong. It was that nobody had written down who had checked it.
