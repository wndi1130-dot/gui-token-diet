#!/usr/bin/env python3
"""Extract bounded, question-specific evidence from a UTF-8 structure snapshot."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def filter_snapshot(
    text: str,
    patterns: list[str],
    *,
    context: int = 0,
    max_chars: int = 8000,
    ignore_case: bool = True,
) -> dict:
    if not patterns:
        raise ValueError("at least one pattern is required")
    if context < 0 or max_chars < 1:
        raise ValueError("context must be >= 0 and max_chars must be >= 1")

    flags = re.IGNORECASE if ignore_case else 0
    lines = text.splitlines()
    selected: set[int] = set()
    matched: dict[str, bool] = {}

    for pattern in patterns:
        regex = re.compile(pattern, flags)
        index = next((i for i, line in enumerate(lines) if regex.search(line)), None)
        matched[pattern] = index is not None
        if index is not None:
            for line_index in range(max(0, index - context), min(len(lines), index + context + 1)):
                selected.add(line_index)

    evidence_full = "\n".join(lines[i].strip() for i in sorted(selected))
    truncated = len(evidence_full) > max_chars
    evidence = evidence_full[:max_chars]
    missing = [pattern for pattern, found in matched.items() if not found]
    success = not missing and not truncated

    source_bytes = len(text.encode("utf-8"))
    output_bytes = len(evidence.encode("utf-8"))
    source_chars = len(text)
    output_chars = len(evidence)

    return {
        "success": success,
        "missingPatterns": missing,
        "truncated": truncated,
        "metrics": {
            "sourceChars": source_chars,
            "outputChars": output_chars,
            "sourceUtf8Bytes": source_bytes,
            "outputUtf8Bytes": output_bytes,
            "sourceLines": len(lines),
            "outputLines": len(evidence.splitlines()) if evidence else 0,
            "charReductionPct": round((1 - output_chars / source_chars) * 100, 2) if source_chars else 0.0,
            "byteReductionPct": round((1 - output_bytes / source_bytes) * 100, 2) if source_bytes else 0.0,
        },
        "evidence": evidence,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 snapshot text file")
    parser.add_argument("--pattern", action="append", required=True, help="Regex; repeat once per required fact")
    parser.add_argument("--context", type=int, default=0, help="Context lines around each first match")
    parser.add_argument("--max-chars", type=int, default=8000, help="Hard output ceiling")
    parser.add_argument("--case-sensitive", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        text = args.input.read_text(encoding="utf-8")
        result = filter_snapshot(
            text,
            args.pattern,
            context=args.context,
            max_chars=args.max_chars,
            ignore_case=not args.case_sensitive,
        )
    except (OSError, UnicodeError, ValueError, re.error) as exc:
        result = {"success": False, "error": type(exc).__name__, "message": str(exc)}
        print(json.dumps(result, ensure_ascii=False))
        return 2

    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["success"] else 2


if __name__ == "__main__":
    sys.exit(main())
