#!/usr/bin/env python3

import unittest

from filter_snapshot import filter_snapshot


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
        self.assertIn("공모명", result["evidence"])
        self.assertIn("접수기간", result["evidence"])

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
        result = filter_snapshot("Status: SAVED", [r"status: saved"])
        self.assertTrue(result["success"])


if __name__ == "__main__":
    unittest.main()
