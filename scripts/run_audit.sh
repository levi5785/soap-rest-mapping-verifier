#!/usr/bin/env bash
set -euo pipefail
PYTHONPATH=src python3 -m soap_rest_mapping_verifier.cli audit --allow-faults
