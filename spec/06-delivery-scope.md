# 06 — Delivery scope

## Purpose

What is handed to the client, and what is not. The default in both directions is
explicit: nothing is delivered unless it is on the first list, and nothing on the
second list is delivered under any circumstance without a separate agreement.

## Delivered

**Scoped scripts.** Only the code paths the delivery actually runs. Alternatives
that were tried and rejected are not shipped as commented-out branches or unused
modules; they belong in the stop record
([05-stop-conditions.md](05-stop-conditions.md)) as prose, not as dead code
someone will later enable.

**Configuration.** Every parameter the delivered scripts read, with defaults
that reproduce the delivered result. No hidden environment-dependent behaviour,
and no values that only work on the practitioner's machine.

**Minimal dependencies.** The smallest set the delivered scripts need, pinned.
A dependency added for one convenience function is removed before delivery. Every
dependency is something the client's team maintains from handover onward.

**Run instructions.** How to run it from a clean environment, what it expects as
input, how long it takes, and what it writes. Written so that someone who was not
in the engagement can follow them.

**Outputs.** The delivered result files themselves, with the metric definitions
that produced them stated in full.

**Manifest.** One record tying it together: file list with hashes, the versions
of the declarations consumed
([01-pit-contract.md](01-pit-contract.md), [02-split-declaration.md](02-split-declaration.md)),
the gate reports, the stop record, and the input data as of a stated date. The
manifest is what makes the delivery checkable rather than merely present.

## Not delivered

**The reference implementation as a whole.** The practitioner's cross-engagement
library. Individual modules may be included when the engagement pays for them and
the contract permits; the library is not.

**The SSOT layer.** This specification and the policies around it. Individual
rules may be quoted in a handover note where they explain a decision. See
[00-repository-layout.md](00-repository-layout.md).

**Anything from another engagement.** Code, configuration, benchmark values,
column dictionaries, notes, and any example drawn from another client's work.
This holds even when a fragment looks generic. If it has not been generalised
through the promotion path in
[00-repository-layout.md](00-repository-layout.md), it does not travel.

**Teaching material.** Explanatory notebooks, tutorials and training content
built during the engagement, unless training was in scope. Where knowledge
transfer is required, it belongs in the run instructions and the handover
session, both of which are bounded.

## Before handover

A short pass over the delivery, every time:

- Does the file list match the manifest exactly, with nothing extra?
- Does it run from a clean environment following only the written instructions?
- Does it reproduce the delivered outputs?
- Does anything in it name, describe or imply another client?
- Does anything in it contain credentials, internal hostnames, or real data that
  was not already the client's?
- Are the known defects and open assumptions from the stop record present in the
  handover note, rather than only in the practitioner's own files?

The fourth and fifth are the ones that cause lasting damage if missed, and they
are the two most easily missed, because the material in question usually looks
harmless in isolation.

## After handover

Retain or destroy the case layer per the contract, on the date the contract
specifies rather than whenever the disk fills. Record which was done. If any
material is retained for a stated period, record where it is and when it expires.
