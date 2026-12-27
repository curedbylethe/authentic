# Review Core

Core stub defining the reviewer role, severities, frozen finding format, independence rules, and attribution.

## Role

Read-only editorial assessment that evaluates a draft against reader intent and invariants without editing files.

## Blocking findings

Conditions that prevent delivery, such as violated invariants or unmet requests.

## Advisory findings

Non-blocking suggestions covering argument, structure, clarity, density, or voice fit.

## Finding format

Each finding records:

- Severity: `blocking` or `advisory`
- Exact quotation from the reviewed text
- Reason the issue matters to this reader
- Smallest fix that resolves it

Each review also lists what to keep and states whether it was `independent` or `same-context`.

## Independence

How fresh-context review differs from same-context review and the limits of instruction-only read-only roles.

## Attribution

Credits for adapted editorial-heuristics methodology and licenses.
