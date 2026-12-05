#!/usr/bin/env python3
"""Fact counters and progress %% for the CCGS desk. No token estimates.

Progress is a weighted checklist of files and gates that exist on disk.
NOT ASSESSED pieces add 0. Spec: intake + SCN sections + STOP + handoffs.
"""
from __future__ import annotations

import json
from pathlib import Path

SCN_MARKERS = (
    "SC-META", "SC-PREMISE", "SC-TONE", "SC-CAST", "SC-STRUCTURE", "SC-ENDINGS", "SC-OPEN",
)


def _count_md(folder):
    if not folder.is_dir():
        return 0, 0
    n, b = 0, 0
    for p in folder.rglob("*"):
        if p.suffix.lower() in {".md", ".txt", ".markdown"} and p.is_file():
            n += 1
            try:
                b += p.stat().st_size
            except OSError:
                pass
    return n, b


def scn_filled(text):
    if not text.strip():
        return 0
    hit = 0
    for mark in SCN_MARKERS:
        if mark in text:
            hit += 1
    acts = text.count("\n## A") + (1 if text.startswith("## A") else 0)
    # 7 named sections + up to 5 structure/scene headings, cap 12
    return min(12, hit + min(5, acts))


def measure(kit):
    kit = Path(kit)
    gdd_n, gdd_b = _count_md(kit / "design" / "gdd")
    scn_n, scn_b = _count_md(kit / "design" / "scenario")
    qs_n, qs_b = _count_md(kit / "design" / "quick-specs")
    nar_n, nar_b = _count_md(kit / "design" / "narrative")
    brief = kit / "design" / "game-brief.md"
    brief_n = 1 if brief.is_file() else 0
    ho = list((kit / "production" / "handoffs").glob("HO-*.md")) if (kit / "production" / "handoffs").is_dir() else []
    stop = (kit / "production" / "STOP").is_file()
    intake_p = kit / "production" / "session-state" / "doc-intake.json"
    intake = {}
    if intake_p.is_file():
        try:
            intake = json.loads(intake_p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            intake = {}
    files = intake.get("files") or []
    unapproved = [f.get("dest") for f in files if not f.get("approved")]
    scenario = kit / "design" / "scenario" / "scenario.md"
    scn_score = 0
    scn_note = "NOT ASSESSED — no design/scenario/scenario.md"
    if scenario.is_file():
        text = scenario.read_text(encoding="utf-8", errors="replace")
        scn_score = scn_filled(text)
        scn_note = "%d/12 scenario headings present (not an author approval)" % scn_score

    weights = {
        "gdd": 20 if gdd_n or brief_n else 0,
        "scenario_file": 20 if scn_n else 0,
        "intake_clean": 15 if files and not unapproved else (15 if not files else 0),
        "scn": round(30 * (scn_score / 12.0)) if scn_n else 0,
        "no_stop": 0 if stop else 10,
        "handoff": 5 if ho else 0,
    }
    percent = min(100, sum(weights.values()))
    docs = gdd_n + scn_n + qs_n + nar_n + brief_n
    bytes_ = gdd_b + scn_b + qs_b + nar_b
    return {
        "documents": docs,
        "bytes": bytes_,
        "gdd_files": gdd_n,
        "scenario_files": scn_n,
        "quick_specs": qs_n,
        "narrative_files": nar_n,
        "handoffs": len(ho),
        "unapproved": unapproved,
        "stop": stop,
        "scn_score": scn_score,
        "scn_note": scn_note,
        "progress_percent": percent,
        "progress_parts": weights,
        "progress_basis": (
            "Percent is a file/gate checklist (GDD, scenario, intake approval, "
            "SCN headings, no STOP, a handoff). It is not playtime and not token cost."
        ),
    }
