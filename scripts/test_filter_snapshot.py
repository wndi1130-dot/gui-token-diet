#!/usr/bin/env python3

import codecs
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from filter_snapshot import filter_snapshot


SCRIPT = Path(__file__).with_name("filter_snapshot.py")
ROOT = SCRIPT.resolve().parents[1]
FACT_LINE = "공모명: 2026년 창원시 AI 데이터 활용 공모전"
FACT_PATTERN = r"^공모명:.*AI 데이터 활용 공모전$"


def run_cli(payload: bytes, pattern: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as temp_dir:
        snapshot = Path(temp_dir) / "snapshot.txt"
        snapshot.write_bytes(payload)
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(snapshot), "--pattern", pattern],
            capture_output=True,
            check=False,
        )


class FilterSnapshotTests(unittest.TestCase):
    def test_extracts_first_exact_match_for_every_required_fact(self):
        text = "\n".join(
            [
                "menu item",
                "공모명: 2026년 창원시 AI 데이터 활용 공모전",
                "unrelated content",
                "접수기간: 2026. 6. 1. ~ 9. 30. 18:00",
                "footer",
            ]
        )
        result = filter_snapshot(
            text,
            [r"공모명:.*AI 데이터 활용 공모전", r"접수기간:.*18:00"],
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["metrics"]["outputLines"], 2)
        self.assertEqual([item["line"] for item in result["perPattern"]], [2, 4])

    def test_missing_required_fact_fails(self):
        result = filter_snapshot("name: present", [r"name:", r"deadline:"])
        self.assertFalse(result["success"])
        self.assertEqual(result["missingPatterns"], [r"deadline:"])

    def test_output_ceiling_fails_instead_of_silent_success(self):
        result = filter_snapshot("target: " + "x" * 100, [r"target:"], max_chars=20)
        self.assertFalse(result["success"])
        self.assertTrue(result["truncated"])
        self.assertEqual(result["metrics"]["outputChars"], 20)

    def test_matching_is_case_insensitive_by_default(self):
        self.assertTrue(filter_snapshot("Status: SAVED", [r"status: saved"])["success"])

    def test_whitespace_match_cannot_succeed_with_empty_evidence(self):
        result = filter_snapshot("   ", [r"^\s+$"])
        self.assertFalse(result["success"])
        self.assertEqual(result["evidence"], "")
        self.assertEqual(result["emptyEvidencePatterns"], [r"^\s+$"])

    def test_raw_line_and_provenance_are_preserved(self):
        result = filter_snapshot("  필수 사실  ", [r"^  필수 사실  $"])
        self.assertTrue(result["success"])
        self.assertEqual(result["evidence"], "  필수 사실  ")
        self.assertEqual(result["perPattern"][0]["raw"], "  필수 사실  ")
        self.assertEqual(result["perPattern"][0]["line"], 1)

    def test_duplicate_requirements_fail_closed(self):
        result = filter_snapshot("fact", [r"fact", r"fact"])
        self.assertFalse(result["success"])
        self.assertEqual(result["duplicatePatterns"], [r"fact"])

    def test_multiple_hits_are_ambiguous_not_first_hit_success(self):
        result = filter_snapshot("fact: old\nfact: current", [r"^fact:"])
        self.assertFalse(result["success"])
        self.assertEqual(result["ambiguousPatterns"], [r"^fact:"])
        self.assertEqual(result["perPattern"][0]["hits"], 2)

    def test_bom_does_not_break_anchored_match(self):
        self.assertTrue(filter_snapshot("\ufefffact", [r"^fact$"])["success"])

    def test_utf8_byte_ceiling_is_enforced(self):
        result = filter_snapshot("사실:" + "가" * 20, [r"^사실:"], max_bytes=12)
        self.assertFalse(result["success"])
        self.assertTrue(result["truncated"])
        self.assertLessEqual(result["metrics"]["outputUtf8Bytes"], 12)

    def test_cli_default_stdout_is_evidence_only_and_small(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            snapshot = Path(temp_dir) / "snapshot.txt"
            snapshot.write_bytes("fact".encode("utf-8-sig"))
            run = subprocess.run(
                [sys.executable, str(SCRIPT), str(snapshot), "--pattern", r"^fact$"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, "fact\n")
        self.assertLessEqual(len(run.stdout.encode("utf-8")), 64)
        self.assertEqual(run.stderr, "")

    def test_cli_reads_powershell_utf16le_bom_crlf_snapshot(self):
        text = "\r\n".join(["menu item", FACT_LINE, "footer"])
        run = run_cli(codecs.BOM_UTF16_LE + text.encode("utf-16-le"), FACT_PATTERN)
        stderr = run.stderr.decode("utf-8", errors="replace")
        self.assertEqual(run.returncode, 0, stderr)
        self.assertEqual(run.stdout, (FACT_LINE + "\n").encode("utf-8"))
        self.assertEqual(run.stderr, b"")

    def test_cli_reads_utf16be_and_utf8_bom_snapshots(self):
        text = "\r\n".join(["menu item", FACT_LINE, "footer"])
        expected = (FACT_LINE + "\n").encode("utf-8")
        payloads = {
            "utf-16be": codecs.BOM_UTF16_BE + text.encode("utf-16-be"),
            "utf-8-sig": codecs.BOM_UTF8 + text.encode("utf-8"),
            "utf-32le": codecs.BOM_UTF32_LE + text.encode("utf-32-le"),
        }
        for label, payload in payloads.items():
            with self.subTest(encoding=label):
                run = run_cli(payload, FACT_PATTERN)
                self.assertEqual(
                    run.returncode, 0, run.stderr.decode("utf-8", errors="replace")
                )
                self.assertEqual(run.stdout, expected)
                self.assertEqual(run.stderr, b"")

    def test_cli_rejects_bomless_cp949_and_tells_how_to_resave(self):
        run = run_cli((FACT_LINE + "\r\n").encode("cp949"), FACT_PATTERN)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, b"")
        error = json.loads(run.stderr.decode("utf-8"))
        self.assertFalse(error["success"])
        self.assertEqual(error["error"], "UnicodeDecodeError")
        self.assertIn("save the snapshot as UTF-8", error["message"])
        # Reading and writing the same file in one PowerShell pipeline empties it.
        self.assertIn("Out-File -Encoding utf8 snapshot-utf8.txt", error["message"])


PATHS_DOCUMENTED_IN_TEXT = re.compile(
    r"(?:scripts|references)/[\w.\-/]+\.(?:py|md|ps1|json)"
)


class DocumentedPathTests(unittest.TestCase):
    def test_documented_script_and_reference_paths_exist(self):
        documents = [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))]
        missing = []
        checked = 0
        for document in documents:
            contents = document.read_text(encoding="utf-8")
            for relative in sorted(set(PATHS_DOCUMENTED_IN_TEXT.findall(contents))):
                checked += 1
                if not (ROOT / relative).is_file():
                    missing.append(
                        f"{relative} ({document.relative_to(ROOT).as_posix()})"
                    )
        self.assertGreater(checked, 0, "no documented repository paths were found")
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
