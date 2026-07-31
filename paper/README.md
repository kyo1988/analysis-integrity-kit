# Paper (in preparation)

**Working title:** *Governed LLM-Assisted Analysis: A Failure-Mode Taxonomy and
an Operational Boundary Specification*

## Summary

Implementation defects in LLM-assisted analysis frequently run to completion,
return values inside a plausible range, and produce correct-looking downstream
output, so they are not caught at runtime and not caught by review. This paper
sets out a ten-item taxonomy of such defects, derived from an audit of the
author's own published analysis in which five of six claims were withdrawn; it
gives an executable check for nine of the ten; and it proposes an operational
specification for contracted analysis work, centred on the set of decisions that
is not delegated to a language model because a wrong answer there is
indistinguishable from a right one.

## Status

In preparation. No manuscript in this directory yet.

## Material

- [docs/failure-modes.md](../docs/failure-modes.md) — the taxonomy and its
  evidence base
- [spec/](../spec) — the operational specification
- [src/analysis_integrity/](../src/analysis_integrity) — the nine checks
