# analysis-integrity-kit

[![DOI](https://zenodo.org/badge/1317948093.svg)](https://doi.org/10.5281/zenodo.21714101)

Executable checks for analysis defects that run to completion, return plausible
numbers, and are wrong.

## Install

```bash
pip install -e .
```

## Use

```python
from analysis_integrity import assert_interval_contains_point

assert_interval_contains_point(0.275, 0.462, 0.627, name="pearson_r")
# IntervalConsistencyError: pearson_r: interval does not contain its point estimate ...
```

Nine checks cover interval consistency, degenerate predictors, weight totals,
temporal order, outcome-derived grouping, configuration schema drift, mirrored
matrices, declared value ranges, and negative controls that cannot fail.

A check that cannot decide raises. Missing dates, empty input, undefined bounds and
metrics whose noise rivals their response to the fit are reported, not passed.

## Why this exists

These checks exist because each one would have caught a specific defect in the
author's own published analysis, which went undetected for ten months. Every
defect ran to completion, returned values inside a plausible range, and produced
correct-looking figures downstream. None raised an error, and five published
claims were withdrawn once the code was re-audited. The failure modes are
documented in [docs/failure-modes.md](docs/failure-modes.md).

## Governance specification

[spec/](spec/) is a companion specification for contracted data science work:
repository layering, point-in-time and split declarations, quality gates, stop
conditions, delivery scope, and the boundary of what is not delegated to an LLM.

## License

MIT for code (`src/`, `tests/`), see [LICENSE](LICENSE). CC BY 4.0 for prose
(`spec/`, `docs/`, `paper/`), see [LICENSE-DOCS](LICENSE-DOCS).

## Citation

Concept DOI (all versions): [10.5281/zenodo.21714101](https://doi.org/10.5281/zenodo.21714101).
Metadata in [CITATION.cff](CITATION.cff); cite a specific version from its own DOI.
