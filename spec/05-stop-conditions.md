# 05 — Stop conditions

## Purpose

An engagement stops when further work stops paying, which is almost never where
the technical optimum sits. This document defines what to watch for and what to
record when the work ends.

## Engagement optimum, not technical optimum

The technically best model is the one with the best score under the chosen
metric. The best model *for the engagement* is the one that can be operated,
explained, and defended within the client's constraints, and it is usually
reached earlier.

Continuing past that point is not neutral. It consumes budget, it spends
evaluation periods that cannot be recovered
([02-split-declaration.md](02-split-declaration.md)), and it accumulates
implementation surface — every additional variant is another place for a defect
that runs to completion and returns a plausible number.

## Four conditions

Any one of these can be decisive on its own. They are not weighted, and the third
or fourth can end an engagement while the score is still improving.

**1. Validity of the evaluation.** If the evaluation can no longer answer the
question, further improvement is unmeasurable. This is the condition to check
first, because everything else is read through it. Symptoms: the holdout is
spent; the confirmation region has been visited more than once; differences
between candidates have fallen below what the split can resolve; the metric has
been changed after seeing results.

**2. Operational constraints.** Whether the client can actually run it: refresh
cadence, latency, upstream dependencies, who maintains it after handover, and
what happens the first time an input is late or missing. A model that cannot be
operated has a score, not a value.

**3. Explainability.** Whether the people who must act on the output can
understand it well enough to trust it, override it, and notice when it is wrong.
Where a decision must be justified to a regulator, an auditor or an internal
committee, this constraint binds harder than accuracy and is not negotiable
downward.

**4. Contractual sufficiency.** Whether what was agreed has been delivered. Once
it has, further work is a new engagement, or a gift. Either is a decision to be
made deliberately, in the open, not drifted into.

## Stopping while still improving

The common case is a metric still creeping upward with each iteration. Improving
is not, on its own, a reason to continue: what matters is whether the improvement
is real under condition 1, and whether it changes anything under conditions 2
through 4. A gain that cannot be distinguished from noise by the split, or that
does not change a single downstream decision, is not a reason to spend another
week.

The opposite case is worth naming too. If none of the four conditions is met and
the result is not usable, the honest stop is a stop with a negative finding:
what was tried, what did not work, and what would be needed. That is a delivery.
It is a more useful one than a number manufactured to look like success.

## The stop record

When the engagement stops, record the following. It is the input to any
continuation, by the practitioner or by whoever comes next.

| Field | Content |
|---|---|
| Date | When work stopped |
| Condition | Which of the four was decisive, and why |
| State | What is delivered, and what state it is in |
| Evaluation | The final numbers, with the role of the period they came from and its consumption count |
| Not done | What was in scope and was not completed |
| Not tried | What was considered and deliberately set aside, with the reason |
| Known defects | Anything known to be wrong or unverified in what is delivered |
| Next | What the next engagement would do first |
| Assumptions | Every assumption still standing, especially in the point-in-time contract |

The two rows that are usually omitted are *not tried* and *known defects*. They
are the two with the most value to a successor, and the two that are impossible
to reconstruct later. Omitting them converts a deliberate choice into an
apparent oversight.

## Relation to the gates

A stop can be called at any gate in [03-quality-gates.md](03-quality-gates.md),
including the first. Stopping at G1 because the data is not what the engagement
was scoped against is a good outcome, reached cheaply. The gate report and the
stop record are then the deliverable.
