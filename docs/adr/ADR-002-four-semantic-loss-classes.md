# ADR-002: Taxonomy of Four High-Risk Banking Translation Loss Classes

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

Banking payment and FX payloads carry strict regulatory and financial precision constraints. Generic diff tools report noisy formatting differences (whitespace, key ordering) while missing domain-critical semantic drift.

## Decision

Classify translation defects into four mutually exclusive, deterministic semantic-loss classes mirrored in `config/policy.json`:
1. `precision_truncation`: `Decimal(xml_fx) != Decimal(str(json_fx))` (catches 4-decimal FX rates truncated to 2-decimal floats).
2. `cardinality_collapse`: `len(xml.findall("Fee")) != len(json["fees"])` (catches XML-to-JSON converters that overwrite repeated sibling tags).
3. `timezone_strip`: Offset (`+04:00` or `Z`) present in XML `<Ts>` but missing in JSON `ts`.
4. `null_empty_conflation`: XML `<Note nil="true">` translated to `""` instead of JSON `null`.

## Alternatives Considered

1. **String-exact XML-to-JSON canonicalization:** Rejected because canonical string diffs flag harmless key-order or formatting changes and drown out real financial defects.
2. **Float epsilon tolerance (`abs(a - b) < 1e-3`):** Rejected because FX rate truncation on high-value wire transfers causes real ledger breaks.

## Consequences

- **Positive:** Produces exact counts by loss class (`28` precision, `24` cardinality, `20` timezone, `16` null/empty) so integration engineers can fix the exact middleware serializer bug.
- **Trade-off:** Evaluates loss classes in priority order; payloads with multiple simultaneous defects report the highest-priority financial defect first.
