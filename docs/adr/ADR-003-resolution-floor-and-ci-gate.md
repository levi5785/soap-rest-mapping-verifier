# ADR-003: False-Positive Resolution Floor Disclosure and Fail-Closed CI Gate

- **Status:** Accepted
- **Date:** 2026-12-28
- **Author:** Lesley Cherian

## Context

Reporting `0` false positives on a finite clean sample (`312` clean pairs) does not mathematically prove a `0.000%` population false-positive rate. Meanwhile, verification scripts that exit `0` on detected defects fail to block broken middleware deployments.

## Decision

1. Compute and publish `resolution_floor_pct = round(100.0 / clean_n, 3)` (`0.321%` for `312` clean payloads) alongside `false_positives = 0`.
2. Return CLI exit code `2` whenever any semantic loss is detected unless `--allow-faults` is explicitly passed.

## Alternatives Considered

1. **Claim "0% false positives guaranteed":** Rejected as statistically overstated for finite test suites.
2. **Warn-only CLI output (exit 0):** Rejected because middleware CI pipelines require a non-zero exit code to halt rollout.

## Consequences

- **Positive:** Gives architecture reviewers an honest statistical floor (`0.321%`) and guarantees broken SOAP-to-REST serializers cannot merge silently.
- **Trade-off:** Exploratory runs inspecting raw defect batches must pass `--allow-faults`.
