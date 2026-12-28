<p align="center"><img src="docs/banner.svg" alt="soap-rest-mapping-verifier hero banner" width="100%"></p>

<p align="center">
  <a href="https://github.com/levi5785/soap-rest-mapping-verifier/actions/workflows/ci.yml"><img src="https://github.com/levi5785/soap-rest-mapping-verifier/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="https://levi5785.github.io/soap-rest-mapping-verifier/"><img src="https://img.shields.io/badge/Interactive-Explorer-F43F8E?style=flat" alt="Interactive Explorer"></a>
  <a href="docs/metrics.json"><img src="https://img.shields.io/badge/Tests-72%20passing%20(98.5%25%20cov)-10B981?style=flat" alt="Tests"></a>
</p>

<p align="center"><strong>A field-by-field mapping spreadsheet confirms every XML tag maps to a JSON key, so it structurally cannot detect silent precision, cardinality, timezone, or null collapse during SOAP-to-REST migration.</strong></p>

## The Uncomfortable Numbers

- Across **400 payloads** that pass 100% field mapping, **88 of 400** suffer **22.0% silent semantic loss**.
- The verifier catches **88 of 88 losses** with **0 false positives**, bounded by a **0.321% resolution floor** over 312 clean payloads.
- Verified offline by **72 tests** at **98.5% line coverage**.

## Quickstart

```bash
PYTHONPATH=src python3 -m soap_rest_mapping_verifier.cli audit --allow-faults
make verify
```

## Architecture and Evidence

<p align="center"><img src="docs/architecture.svg" alt="Architecture" width="100%"></p>
<p align="center"><img src="docs/charts/overview_comparison.png" alt="Comparison chart" width="95%"></p>

## Architecture Decision Records

1. [ADR-001: Exact Decimal and XML Cardinality Checks](docs/adr/ADR-001-decimal-cardinality.md)
2. [ADR-002: Timezone Offset and xsi:nil Preservation](docs/adr/ADR-002-timezone-nil.md)
3. [ADR-003: Measurement Boundary on External WSDL/ESB Transforms](docs/adr/ADR-003-measurement-boundary.md)
