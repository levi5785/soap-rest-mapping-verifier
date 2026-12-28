"""Executable SOAP/XML to REST/JSON semantic fidelity verifier."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from decimal import Decimal


def generate_pairs(seed: int = 42, total: int = 400) -> list[dict]:
    """Generate 400 schema-valid SOAP XML and translated REST JSON payload pairs."""
    if total < 100:
        raise ValueError("total must be at least 100")
    pairs: list[dict] = []

    def add(xml: str, js: dict, gt: str) -> None:
        pairs.append({"id": f"MAP-{seed}-{len(pairs)+1:04d}", "xml": xml, "json": js, "gt": gt})

    for i in range(28):
        rate = f"3.67{25 + (i % 70):02d}"
        xml = (
            f"<Pay><Fx>{rate}</Fx><Ts>2026-06-15T12:00:00+04:00</Ts>"
            "<Note>ok</Note><Fee>10.00</Fee></Pay>"
        )
        js = {
            "fx": round(float(rate), 2),
            "ts": "2026-06-15T12:00:00+04:00",
            "note": "ok",
            "fees": ["10.00"],
        }
        add(xml, js, "precision_truncation")
    for _ in range(24):
        xml = (
            "<Pay><Fx>1.0000</Fx><Ts>2026-06-15T12:00:00+04:00</Ts>"
            "<Note>ok</Note><Fee>10.00</Fee><Fee>2.50</Fee></Pay>"
        )
        js = {"fx": "1.0000", "ts": "2026-06-15T12:00:00+04:00", "note": "ok", "fees": ["2.50"]}
        add(xml, js, "cardinality_collapse")
    for _ in range(20):
        xml = (
            "<Pay><Fx>1.0000</Fx><Ts>2026-06-15T12:00:00+04:00</Ts>"
            "<Note>ok</Note><Fee>10.00</Fee></Pay>"
        )
        js = {"fx": "1.0000", "ts": "2026-06-15T12:00:00", "note": "ok", "fees": ["10.00"]}
        add(xml, js, "timezone_strip")
    for _ in range(16):
        xml = (
            '<Pay><Fx>1.0000</Fx><Ts>2026-06-15T12:00:00+04:00</Ts>'
            '<Note nil="true"></Note><Fee>10.00</Fee></Pay>'
        )
        js = {"fx": "1.0000", "ts": "2026-06-15T12:00:00+04:00", "note": "", "fees": ["10.00"]}
        add(xml, js, "null_empty_conflation")
    while len(pairs) < total:
        xml = (
            "<Pay><Fx>3.6725</Fx><Ts>2026-06-15T12:00:00+04:00</Ts>"
            "<Note>clean</Note><Fee>10.00</Fee></Pay>"
        )
        js = {"fx": "3.6725", "ts": "2026-06-15T12:00:00+04:00", "note": "clean", "fees": ["10.00"]}
        add(xml, js, "clean")
    return pairs


def verify_pair(pair: dict) -> str:
    """Return semantic loss class or clean for one SOAP/REST pair."""
    root = ET.fromstring(pair["xml"])
    js = pair["json"]
    if Decimal(root.findtext("Fx", "0")) != Decimal(str(js["fx"])):
        return "precision_truncation"
    if len(root.findall("Fee")) != len(js.get("fees", [])):
        return "cardinality_collapse"
    xts, jts = root.findtext("Ts", ""), str(js.get("ts", ""))
    if (("+" in xts[10:]) or xts.endswith("Z")) and not (("+" in jts[10:]) or jts.endswith("Z")):
        return "timezone_strip"
    note_el = root.find("Note")
    if note_el is not None and note_el.attrib.get("nil") == "true" and js.get("note") is not None:
        return "null_empty_conflation"
    return "clean"


def audit_pairs(pairs: list[dict]) -> dict:
    """Audit all XML/JSON translation pairs."""
    losses = sum(1 for p in pairs if p["gt"] != "clean")
    exact = sum(1 for p in pairs if p["gt"] != "clean" and verify_pair(p) == p["gt"])
    fp = sum(1 for p in pairs if p["gt"] == "clean" and verify_pair(p) != "clean")
    by_cls: dict[str, int] = {}
    rows = []
    for p in pairs:
        pred = verify_pair(p)
        if pred != "clean":
            by_cls[pred] = by_cls.get(pred, 0) + 1
            rows.append(
                {"payload_id": p["id"], "sheet": "100% MAPPED", "loss": pred, "gt": p["gt"]}
            )
    clean_n = len(pairs) - losses
    return {
        "total_payloads": len(pairs),
        "true_losses": losses,
        "silent_loss_pct": round((losses / len(pairs)) * 100.0, 1),
        "exact_matches": exact,
        "false_positives": fp,
        "resolution_floor_pct": round(100.0 / clean_n, 3),
        "by_class": by_cls,
        "rows": rows,
    }
