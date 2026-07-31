# Gate report

One page per gate. See [../03-quality-gates.md](../03-quality-gates.md) for the
six gates. Write `Expected` *before* the gate runs.

```
Gate:       G1 data intake | G2 point-in-time | G3 split | G4 baseline | G5 model | G6 evaluation
Date:       YYYY-MM-DD
Reviewer:   <person>
Status:     reviewed - proceed | reviewed - proceed with exception | stopped

Expected:   <what was expected, written before the gate ran>

Observed:   <what was observed, with numbers>

Deviations: <one line each, or "none">

Decision:   <what was decided>

Rationale:  <why, in one or two sentences>

Open:       <anything unresolved that the next gate inherits, or "none">
```

## Worked skeleton

```
Gate:       G4 baseline
Date:       2026-01-01
Reviewer:   analyst
Status:     reviewed - proceed with exception

Expected:   Seasonal naive scored through the same evaluation code as every
            candidate, on the declared validation periods, with a metric within
            the range seen during discovery.

Observed:   Seasonal naive scored on all declared origins. Metric within the
            expected range. Two origins produced no score because an upstream
            input was missing for those dates.

Deviations: - 2 of 26 origins unscored, missing upstream input.

Decision:   Proceed. The two origins are excluded from every model's score, not
            from the baseline alone.

Rationale:  Excluding them consistently keeps the comparison fair; excluding
            them from one side only would flatter whichever side kept them.

Open:       Confirm with the source owner whether the missing input recurs
            monthly. Carried to G5.
```
