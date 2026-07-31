# Governance specification for contracted data science

A working specification for running contracted analysis and forecasting
engagements: how a repository is layered, what has to be declared before
modelling starts, where the review points are, what is not delegated to a
language model, when to stop, and what is delivered.

It is written for the case of a single practitioner, or a very small team,
working inside a client's constraints under a fixed engagement. Nothing here
requires a particular vendor, framework or platform.

## Documents

| Document | Subject |
|---|---|
| [00-repository-layout.md](00-repository-layout.md) | Four layers, and which of them a client ever sees |
| [01-pit-contract.md](01-pit-contract.md) | Declaring when each feature became available |
| [02-split-declaration.md](02-split-declaration.md) | Declaring and consuming evaluation periods |
| [03-quality-gates.md](03-quality-gates.md) | Six review points and the format of their output |
| [04-llm-boundary.md](04-llm-boundary.md) | What is not delegated to a language model, and why |
| [05-stop-conditions.md](05-stop-conditions.md) | Stopping at the engagement optimum |
| [06-delivery-scope.md](06-delivery-scope.md) | What is handed over and what is not |

[templates/](templates) holds minimal skeletons for the three artefacts these
documents require: a point-in-time contract, a split declaration, and a gate
report.

## Two premises

**Declarations are made by a person and kept as a record.** The correctness of a
point-in-time contract or a split is a claim about the world, not a property of
a data frame. Automation can check that a declaration is internally consistent;
it cannot check that the declaration is true. So the specification asks for
declarations to be written down, dated, and revisited, rather than inferred.

**Review points inform a decision; they do not make one.** Each gate emits a
short summary a person reads. A gate that blocks automatically will eventually
be worked around, and the workaround will not be recorded. A gate that reports
leaves a trace whatever is decided.

## Relation to the checks

[`docs/failure-modes.md`](../docs/failure-modes.md) documents ten implementation
failure modes observed in an audit of the author's own published analysis, and
[`src/analysis_integrity/`](../src/analysis_integrity) implements nine of them as
assertions. This specification is the process side of the same problem: the
assertions catch defects that reach the code, and the declarations here reduce
the number that get there.

Licensed CC BY 4.0; see [LICENSE-DOCS](../LICENSE-DOCS).
