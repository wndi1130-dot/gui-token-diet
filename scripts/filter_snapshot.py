#!/usr/bin/env python3
"""Extract bounded, question-specific evidence from a UTF-8 structure snapshot.

Windows PowerShell saves snapshots as BOM-marked UTF-16, so BOM-marked UTF-8,
UTF-16, and UTF-32 files are decoded too; a BOM-less file must be strict UTF-8.
"""

from __future__ import annotations

import argparse
import codecs
import json
import re
import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", newline="\n")


def _decode_snapshot(data: bytes) -> str:
    # Only a BOM decides the codec: guessing CP949 could turn mojibake into evidence.
    # UTF-32LE starts with the UTF-16LE BOM, so it has to be tested first.
    if data.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        text = data.decode("utf-32")
    elif data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        text = data.decode("utf-16")
    elif data.startswith(codecs.BOM_UTF8):
        text = data.decode("utf-8-sig")
    else:
        text = data.decode("utf-8")
    # read_text() used to fold CRLF here; keep line handling identical.
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _unique_duplicates(values: list[str]) -> list[str]:
    seen: set[str] = set()
    duplicates: list[str] = []
    for value in values:
        if value in seen and value not in duplicates:
            duplicates.append(value)
        seen.add(value)
    return duplicates


def _bounded_prefix(text: str, max_chars: int, max_bytes: int) -> tuple[str, bool]:
    bounded = text[:max_chars]
    truncated = len(text) > max_chars
    encoded = bounded.encode("utf-8")
    if len(encoded) > max_bytes:
        bounded = encoded[:max_bytes].decode("utf-8", errors="ignore")
        truncated = True
    return bounded, truncated


def filter_snapshot(
    text: str,
    patterns: list[str],
    *,
    context: int = 0,
    max_chars: int = 8000,
    max_bytes: int = 8000,
    ignore_case: bool = True,
) -> dict:
    if not patterns:
        raise ValueError("at least one pattern is required")
    if context < 0 or max_chars < 1 or max_bytes < 1:
        raise ValueError("context must be >= 0 and output ceilings must be >= 1")

    text = text.removeprefix("\ufeff")
    flags = re.IGNORECASE if ignore_case else 0
    lines = text.splitlines()
    selected: set[int] = set()
    per_pattern: list[dict] = []
    missing: list[str] = []
    empty_evidence: list[str] = []
    ambiguous: list[str] = []
    duplicates = _unique_duplicates(patterns)

    for ordinal, pattern in enumerate(patterns):
        regex = re.compile(pattern, flags)
        raw_hits = [i for i, line in enumerate(lines) if regex.search(line)]
        usable_hits = [i for i in raw_hits if lines[i].strip()]
        first = usable_hits[0] if usable_hits else None

        if first is None:
            missing.append(pattern)
            if raw_hits:
                empty_evidence.append(pattern)
        else:
            for line_index in range(
                max(0, first - context), min(len(lines), first + context + 1)
            ):
                selected.add(line_index)
            if len(usable_hits) > 1 and pattern not in ambiguous:
                ambiguous.append(pattern)

        per_pattern.append(
            {
                "index": ordinal,
                "pattern": pattern,
                "found": first is not None,
                "line": first + 1 if first is not None else None,
                "hits": len(usable_hits),
                "emptyHits": len(raw_hits) - len(usable_hits),
                "raw": lines[first] if first is not None else None,
            }
        )

    evidence_full = "\n".join(lines[i] for i in sorted(selected)).strip("\r\n")
    evidence, truncated = _bounded_prefix(evidence_full, max_chars, max_bytes)
    final_evidence_valid = bool(evidence.strip()) and all(
        not item["found"] or item["raw"] in evidence for item in per_pattern
    )
    fact_complete = not missing and not empty_evidence and final_evidence_valid
    success = fact_complete and not duplicates and not ambiguous and not truncated

    source_bytes = len(text.encode("utf-8"))
    output_bytes = len(evidence.encode("utf-8"))
    source_chars = len(text)
    output_chars = len(evidence)

    return {
        "success": success,
        "factComplete": fact_complete,
        "missingPatterns": missing,
        "emptyEvidencePatterns": empty_evidence,
        "ambiguousPatterns": ambiguous,
        "duplicatePatterns": duplicates,
        "truncated": truncated,
        "perPattern": per_pattern,
        "metrics": {
            "sourceChars": source_chars,
            "outputChars": output_chars,
            "sourceUtf8Bytes": source_bytes,
            "outputUtf8Bytes": output_bytes,
            "sourceLines": len(lines),
            "outputLines": len(evidence.splitlines()) if evidence else 0,
            "charReductionPct": round((1 - output_chars / source_chars) * 100, 2)
            if source_chars
            else 0.0,
            "byteReductionPct": round((1 - output_bytes / source_bytes) * 100, 2)
            if source_bytes
            else 0.0,
        },
        "evidence": evidence,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input",
        type=Path,
        help="Snapshot text file: UTF-8, or BOM-marked UTF-8/UTF-16 (PowerShell 5.1 redirects)",
    )
    parser.add_argument(
        "--pattern", action="append", required=True, help="Regex; repeat per required fact"
    )
    parser.add_argument("--context", type=int, default=0, help="Context lines around each match")
    parser.add_argument("--max-chars", type=int, default=8000, help="Character ceiling")
    parser.add_argument("--max-bytes", type=int, default=8000, help="UTF-8 byte ceiling")
    parser.add_argument("--case-sensitive", action="store_true")
    parser.add_argument(
        "--json", action="store_true", help="Emit the full audit envelope instead of evidence only"
    )
    return parser.parse_args()


def _failure_summary(result: dict) -> dict:
    return {
        key: result[key]
        for key in (
            "success",
            "missingPatterns",
            "emptyEvidencePatterns",
            "ambiguousPatterns",
            "duplicatePatterns",
            "truncated",
        )
    }


def _error_message(exc: Exception) -> str:
    message = str(exc)
    if isinstance(exc, UnicodeDecodeError):
        message += (
            "; save the snapshot as UTF-8"
            ". If it was written in the Windows code page, Windows PowerShell 5.1 can convert it:"
            " Get-Content snapshot.txt | Out-File -Encoding utf8 snapshot-utf8.txt"
        )
    return message


def main() -> int:
    args = parse_args()
    try:
        text = _decode_snapshot(args.input.read_bytes())
        result = filter_snapshot(
            text,
            args.pattern,
            context=args.context,
            max_chars=args.max_chars,
            max_bytes=args.max_bytes,
            ignore_case=not args.case_sensitive,
        )
    except (OSError, UnicodeError, ValueError, re.error) as exc:
        error = {"success": False, "error": type(exc).__name__, "message": _error_message(exc)}
        sys.stderr.write(json.dumps(error, ensure_ascii=False) + "\n")
        return 2

    if args.json:
        sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")
    elif result["success"]:
        sys.stdout.write(result["evidence"] + "\n")
    else:
        sys.stderr.write(json.dumps(_failure_summary(result), ensure_ascii=False) + "\n")
    return 0 if result["success"] else 3


if __name__ == "__main__":
    sys.exit(main())
