# 00 — Repository layout

## Purpose

An engagement accumulates four kinds of material with four different lifetimes.
Mixing them is how client-specific detail ends up in reusable assets, and how
reusable assets end up delivered by accident. This document separates them.

## The four layers

### SSOT — non-negotiable rules

The policies that hold across every engagement: the specification you are
reading, the definitions of the gates, the boundary of delegation, the delivery
rules.

- **Regenerable:** no. This layer is written by hand and changed deliberately.
- **Changes:** between engagements, never mid-engagement to accommodate one.
- **Goes to the client:** no. Individual rules may be quoted in a proposal or a
  handover note; the layer itself is not delivered.

If an engagement makes a rule here look wrong, that is a finding worth recording.
Fix it after delivery, not during.

### Reference — the practitioner's own implementation

Working code the practitioner maintains across engagements: loaders, validators,
splitters, baselines, evaluation and reporting utilities.

- **Regenerable:** no. This is an asset, maintained and versioned like any
  library.
- **Changes:** continuously, and independently of any single engagement.
- **Goes to the client:** no, not as a whole. Individual modules may be copied
  into a delivery when the engagement pays for them and the contract permits.

The reference layer must contain nothing that identifies an engagement. If a
routine only makes sense with one client's column names, it belongs in that
engagement's case layer until it has been generalised.

### Generated — per-engagement, disposable

The scripts, configurations and notebooks produced for one engagement, derived
from the reference layer and the engagement's declarations.

- **Regenerable:** yes, and this is the test that matters. If a file in this
  layer cannot be reproduced from the reference layer plus the declared inputs,
  either it belongs in the case layer or the reference layer is missing
  something.
- **Changes:** throughout the engagement.
- **Goes to the client:** in part. The scoped subset defined in
  [06-delivery-scope.md](06-delivery-scope.md) is delivered; the rest is not.

### Case — engagement-specific, never published

Everything that identifies the engagement: client data, sample extracts, column
dictionaries, meeting notes, correspondence, credentials, environment details,
run logs containing real values.

- **Regenerable:** no, and irrelevant — this layer is never recreated, only
  retained or destroyed per contract.
- **Changes:** throughout the engagement.
- **Goes to the client:** it originated there. Nothing from this layer travels
  anywhere else.

The case layer is excluded from version control in any repository that could
become public. This repository's `.gitignore` excludes `case/` for that reason,
and the exclusion is worth carrying into any repository built from this
specification.

## Direction of flow

Material moves **case to generated to reference to SSOT**, and only ever by a
deliberate act of generalisation that strips identifying detail. Material never
moves the other way in identifiable form: the reference layer is copied into
generated artefacts, but nothing engagement-specific is written back into it.

The one-line test before promoting anything out of the case layer: *would this
still make sense, and still be publishable, if the reader had never heard of the
client?* If not, it stays.

## What runs in the client environment

Only generated material and case data, and only the subset that is scoped.
Neither the SSOT layer nor the whole reference layer is placed in a client
environment. Two reasons, one commercial and one practical: the reference layer
is an asset that the engagement has not bought, and code that has not been
scoped for the environment will be run there anyway if it is present.

## Minimum record

For each engagement, record which reference-layer version the generated layer
was produced from, and which declarations it consumed. That record is what makes
the "regenerable" property above verifiable rather than aspirational.
