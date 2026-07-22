#!/usr/bin/env python3
"""Run deterministic v1.0 release gates without network access."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from filter_snapshot import filter_snapshot


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "evals" / "offline_fixtures.json"
FILTER = ROOT / "scripts" / "filter_snapshot.py"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def build_snapshot(case: dict) -> str:
    noise = [
        f"navigation-noise-{index:04d}: unrelated menu footer help policy content"
        for index in range(case["noiseLines"])
    ]
    stride = max(1, len(noise) // (len(case["facts"]) + 1))
    for offset, fact in enumerate(case["facts"], start=1):
        noise.insert(offset * stride, fact)
    return "\n".join(noise)


def gate_offline_fixtures(config: dict) -> list[dict]:
    rows = []
    for case in config["cases"]:
        source = build_snapshot(case)
        result = filter_snapshot(source, case["patterns"])
        require(result["success"], f"{case['id']}: extraction failed: {result}")
        require(
            result["metrics"]["outputLines"] == len(case["facts"]),
            f"{case['id']}: fact count mismatch",
        )
        require(
            all(fact in result["evidence"] for fact in case["facts"]),
            f"{case['id']}: expected fact missing",
        )
        reduction = result["metrics"]["byteReductionPct"]
        require(
            reduction >= config["minimumByteReductionPct"],
            f"{case['id']}: byte reduction {reduction}% below gate",
        )
        rows.append({"id": case["id"], "facts": len(case["facts"]), "byteReductionPct": reduction})
    return rows


def gate_small_stdout() -> int:
    with tempfile.TemporaryDirectory() as temp_dir:
        snapshot = Path(temp_dir) / "fact.txt"
        snapshot.write_text("fact", encoding="utf-8")
        run = subprocess.run(
            [sys.executable, str(FILTER), str(snapshot), "--pattern", r"^fact$"],
            capture_output=True,
            check=False,
        )
    require(run.returncode == 0, run.stderr.decode("utf-8", errors="replace"))
    require(run.stdout == b"fact\n", f"unexpected default stdout: {run.stdout!r}")
    require(len(run.stdout) <= 64, "small-task stdout exceeds 64 bytes")
    return len(run.stdout)


def extract_core(skill_text: str) -> str:
    match = re.search(r"(?s)<!-- CORE_BEGIN -->\r?\n(.*?)\r?\n<!-- CORE_END -->", skill_text)
    require(match is not None, "CORE markers missing")
    return match.group(1)


def gate_context(config: dict) -> dict:
    skill_bytes = (ROOT / "SKILL.md").read_bytes()
    chrome_bytes = (ROOT / "references" / "chrome.md").read_bytes()
    skill_text = skill_bytes.decode("utf-8")
    core = extract_core(skill_text)
    require(len(core) <= config["maximumCoreChars"], "CORE grew beyond v0.1 baseline")
    banned = re.findall(r"(?i)playwright|devtools|powershell|python|nodeRepl|mcp__|\bCDP\b", core)
    require(not banned, f"tool-specific names leaked into CORE: {banned}")
    preread = len(skill_bytes) + len(chrome_bytes)
    require(preread <= config["maximumRoutinePrereadBytes"], f"routine preread is {preread} bytes")
    return {"coreChars": len(core), "routinePrereadBytes": preread}


def gate_visual_exception() -> None:
    evals = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
    visual = next((case for case in evals["behavior_cases"] if case["id"] == "visual-required"), None)
    require(visual is not None, "visual-required behavior case missing")
    require(any("화면" in item for item in visual["must_do"]), "visual exception was weakened")


def main() -> int:
    config = json.loads(FIXTURES.read_text(encoding="utf-8"))
    try:
        fixture_rows = gate_offline_fixtures(config)
        stdout_bytes = gate_small_stdout()
        context = gate_context(config)
        gate_visual_exception()
    except (AssertionError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    print(
        json.dumps(
            {
                "success": True,
                "offlineFixtures": fixture_rows,
                "smallTaskStdoutBytes": stdout_bytes,
                **context,
                "visualException": "present",
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
