# 02 — Split declaration

## Purpose

Evaluation periods are a finite resource. Every look at a period spends some of
its ability to give an honest answer, and the spending is invisible: nothing in
the output records how many times a period has been examined. This document
defines how splits are declared and how their consumption is recorded.

## Rolling origin

Time series are split by origin, not at random. For each origin, the model sees
data up to that origin and is scored on the horizon after it. Origins advance
across the evaluation window.

Three parameters are declared and then left alone: the horizon, the spacing
between origins, and the gap between the end of training and the start of
scoring. The gap exists because a model deployed at an origin does not have that
origin's data instantly; it has whatever the point-in-time contract
([01-pit-contract.md](01-pit-contract.md)) says it has.

## Four roles

Each period carries one role, declared before anything is fitted.

**Discovery.** Where features are invented, transformations are tried, and
hypotheses are formed. Unlimited looks. Results from this region are never
reported as performance.

**Validation.** Where candidate models are compared and hyperparameters are
chosen. Looks are counted. Anything selected here is selected *on* this region,
so its performance here is optimistic by an unknown amount.

**Confirmation.** Where a small number of finalists — ideally one — are scored
once each. The number of models entering confirmation is declared before
confirmation runs.

**Holdout.** Untouched until delivery. One evaluation, at the end. If it is
looked at twice, it is no longer a holdout, and the second look is not the answer
to any question that was posed before the first.

## The consumption record

For each period, keep a running record: the role, the date of each look, what was
run, and what was decided as a result. The record is append-only. Entries are not
removed when a result is discarded — a discarded result was still a look.

This record exists because the alternative is remembering, and the failure it
prevents is a specific and common one: **a period that has been examined
repeatedly is described in the final report as a fresh holdout.** The rule is
plain and admits no exception:

> A period that has been evaluated is not called a holdout afterwards, whatever
> the result was and however the result was used.

If a period's role has to change, change it explicitly, record the change and the
reason, and treat everything measured on it before the change as validation.
Roles may be downgraded — holdout to validation, validation to discovery — never
upgraded.

## Reporting

A performance number is reported with the role of the period it came from and the
number of looks that period had taken by then. A number without those two facts
is not interpretable, and the difference between a validation number and a
confirmation number is usually larger than the difference between the models
being compared.

Where a holdout has been spent and no untouched period remains, say so. An
honest statement that no clean evaluation is available is more useful than a
number that reads as one.

## Mechanical checks

- Every period in the evaluation window has exactly one declared role.
- Roles do not overlap in time.
- Training data for each origin ends before that origin's scoring window begins,
  with the declared gap respected.
- The number of models scored on the confirmation region does not exceed the
  number declared beforehand.
- No period marked holdout has more than one entry in the consumption record.

The grouping check
([`assert_grouping_precedes_outcome`](../src/analysis_integrity/grouping.py))
applies to the third of these, and to any cohort or stratum defined over the
same windows.

## Artefact

[templates/split.yaml](templates/split.yaml).
