# 01 — Point-in-time contract

## Purpose

A feature used to predict an event must have been observable before that event
occurred. Whether it was is a fact about how the source system records data, not
something readable from the data frame. This document defines how that fact is
declared and kept.

## The declaration

For every feature entering a model, one entry states four things.

| Field | Meaning |
|---|---|
| `event_time` | When the underlying event happened |
| `available_time` | When the value first became readable to the pipeline |
| `revision` | Whether the value is later restated, and if so how |
| `basis` | How the two times above were established |

`available_time` is the field that matters and the field most often assumed. It
is not the timestamp on the row. It is the moment a query run in production would
first have returned that value, which is later than `event_time` by the reporting
lag of the source system, and later again for anything restated after the fact.

`basis` records where the answer came from: a named person, a system document, a
measurement, or an assumption. An assumption is an acceptable basis. An
undeclared assumption is not.

## What is not automated

Whether an as-of join is correct is not decided by code. A join can be
syntactically valid, run without error, produce a fully populated frame, and
still attach values that were not knowable at the time. Nothing in the output
distinguishes that case from the correct one.

So: **a person declares the point-in-time contract, and the declaration is kept
as a record.** Tooling checks that the declaration is internally consistent —
that `available_time` is never earlier than `event_time`, that every model
feature has an entry, that the join respects the declared times. Tooling does not
originate the declaration and does not overrule it.

This is the same argument as
[04-llm-boundary.md](04-llm-boundary.md) makes for delegation: the contract is a
claim about the world, and only a person is accountable for it.

## Mechanical checks

Given a declaration, these can be checked automatically:

- Every feature used by the model has an entry. No entry, no feature.
- `available_time` is at or after `event_time` for every row.
- For each training row, every feature's `available_time` precedes the target's
  `event_time`. The
  [`assert_temporal_order`](../src/analysis_integrity/temporal.py) check applies
  directly here.
- Any feature marked as revised has a stated rule for which revision the
  pipeline reads, and the pipeline follows it.

Passing all four says the pipeline is consistent with the declaration. It says
nothing about whether the declaration is true.

## Revisions

A restated value is two facts: what was readable at the time, and what is
readable now. Training on the second while claiming the first is a leak that no
volume of validation will reveal, because the validation data is restated too.

Declare, per feature, which of the two the pipeline reads, and prefer the
as-known-at-the-time value for anything the model will see in production. Where
only restated values exist, say so in the declaration and treat the resulting
performance as an upper bound.

## When the contract changes

A point-in-time contract is revisited when a new source is added, when a source
system changes its reporting cadence, or when someone discovers that a stated
`available_time` was wrong. Each revision is dated and kept. Superseded versions
are not deleted: an evaluation result is only interpretable against the contract
in force when it was produced.

## Artefact

[templates/pit.yaml](templates/pit.yaml).
