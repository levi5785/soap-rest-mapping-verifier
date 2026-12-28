# ADR-001: Executable Semantic Oracle Beyond Field-Level Mapping Sheets

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

During SOAP/XML-to-REST/JSON core banking migrations, teams sign off when every XPath column is matched to a JSON key in an Excel mapping sheet and both payloads pass XSD/JSON Schema validation. Yet schema-valid JSON routinely ships silent data corruption: rounded FX rates, dropped repeated fee nodes, stripped timezone offsets, and `xsi:nil` conflated with empty strings.

## Decision

Verify translated XML/JSON payload pairs using an executable Python semantic oracle (`verify_pair()`) powered by `decimal.Decimal` and `xml.etree.ElementTree`, auditing exact numeric, cardinality, timezone, and null semantics rather than field presence alone.

## Alternatives Considered

1. **XSD + JSON Schema validation only:** Rejected because `"fx": 3.67` and `"ts": "2026-06-15T12:00:00"` are completely schema-valid while silently corrupting settlement values and cutoffs.
2. **XSLT unit tests inside enterprise ESB tooling:** Rejected because ESB-bound test suites are slow, opaque to business analysts, and unavailable in lightweight GitHub Actions CI pipelines.

## Consequences

- **Positive:** Catches `88 of 88` (`22.0%` of the 400-payload batch) silent semantic losses that mapping sheets mark `100% MAPPED`, with `0` false positives.
- **Trade-off:** Requires paired XML/JSON test fixtures from representative production payment flows.
