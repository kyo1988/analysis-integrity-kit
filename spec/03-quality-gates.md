# 03 — Quality gates

## Purpose

Six points in an engagement where work stops, a short summary is produced, and a
person decides whether to continue. This document defines the six and the format
of what they emit.

## Gates do not block

A gate emits a summary. It does not halt the pipeline on its own.

This is deliberate. An automatic block is eventually circumvented under schedule
pressure — a threshold is loosened, a flag is passed, a step is skipped — and the
circumvention leaves no trace, because the mechanism that would have recorded it
is the one being bypassed. A gate that reports produces a record whichever way
the decision goes, including the decision to proceed despite a problem. The
record is the point.

The corollary: a gate whose summary nobody reads has failed, regardless of what
it computed. Keep the summaries short enough to be read.

## The six gates

### G1 — Data intake

Row counts, date coverage, missingness by column, cardinality of keys,
duplicated keys, and the units and ranges of the principal variables. Compare
each against what was expected before the data arrived.

Decision: is this the data the engagement was scoped against?

### G2 — Point-in-time

Every model feature has an entry in the contract; `available_time` is never
before `event_time`; the join respects the declared times. See
[01-pit-contract.md](01-pit-contract.md).

Decision: is the contract complete, and is anything in it an assumption that
needs confirming with the client before modelling proceeds?

### G3 — Split

Roles assigned, no overlaps, gap respected, consumption record current. See
[02-split-declaration.md](02-split-declaration.md).

Decision: is the evaluation design fixed, and has any period already been spent?

### G4 — Baseline

At least one naive baseline — last value, seasonal naive, a simple mean — scored
on the same split, with the same metric, through the same evaluation code as
every candidate model.

Decision: is there a baseline to beat, and does the evaluation code produce a
sane number on a model whose behaviour is known?

The last clause is the reason this gate exists. A baseline is a test of the
evaluation harness as much as a benchmark for the model. If the harness is
detached from the fit — the failure mode in
[docs/failure-modes.md](../docs/failure-modes.md) FM-06 — the baseline is where
it shows.

### G5 — Model

For each candidate: what it is, what it consumed, how long it took to fit, and
where it beat and lost to the baseline. Losses are reported, not summarised away.

Decision: which candidates, and how many, go to confirmation?

### G6 — Evaluation

Metric definitions stated in full — including aggregation order, treatment of
zeros, and weighting — and applied identically across models. Point estimates
reported with intervals; every interval checked against its own point estimate
using
[`assert_interval_contains_point`](../src/analysis_integrity/intervals.py).

Decision: is the reported result the result, and does it support what the report
says it supports?

## Report format

One page per gate, in this shape:

```
Gate:      G4 baseline
Date:      2026-04-02
Status:    reviewed - proceed | reviewed - proceed with exception | stopped
Expected:  <what was expected, stated before the gate ran>
Observed:  <what was observed, with numbers>
Deviations:<each difference, one line, or "none">
Decision:  <what was decided, and by whom>
Rationale: <why, in one or two sentences>
Open:      <anything unresolved that the next gate inherits>
```

`Expected` is written before the gate runs. Written afterwards it records what
was seen, which is not the same thing and catches nothing.

An exception is recorded as an exception. Proceeding despite a deviation is a
legitimate decision; recording it as a clean pass is not.

## Artefact

[templates/gate-report.md](templates/gate-report.md).
