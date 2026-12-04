import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


os.environ.setdefault("PYTHONIOENCODING", "utf-8")

ROOT = Path(__file__).resolve().parents[1]
UTILS = ROOT / "utils"
sys.path.insert(0, str(UTILS))

from collision_check import aabb_overlap, exact_violation, polygon_distance  # noqa: E402


class GeometryTests(unittest.TestCase):
    def test_both_mode_rejects_aabb_false_positive(self):
        first = {"id": "A", "x": 0, "y": 0, "w": 100, "h": 10, "rotation": 45}
        second = {"id": "B", "x": 0, "y": 30, "w": 100, "h": 10, "rotation": 45}

        self.assertIsNotNone(aabb_overlap(first, second))
        self.assertGreater(polygon_distance(first, second), 0)
        self.assertIsNone(exact_violation(first, second, 0))

    def test_clearance_uses_true_total_gap(self):
        first = {"id": "A", "x": 0, "y": 0, "w": 10, "h": 10, "rotation": 0}
        second = {"id": "B", "x": 15, "y": 0, "w": 10, "h": 10, "rotation": 0}

        self.assertAlmostEqual(polygon_distance(first, second), 5)
        self.assertIsNone(exact_violation(first, second, 5))
        violation = exact_violation(first, second, 6)
        self.assertEqual(violation["kind"], "clearance")
        self.assertEqual(violation["gap"], 5)

    def test_cli_reports_one_exact_violation_in_both_mode(self):
        payload = {
            "boxes": [
                {"id": "U1", "x": 0, "y": 0, "w": 20, "h": 20, "rotation": 0},
                {"id": "C1", "x": 10, "y": 10, "w": 10, "h": 10, "rotation": 0},
            ]
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "boxes.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(UTILS / "collision_check.py"), str(input_path), "--mode", "both"],
                check=False,
                capture_output=True, text=True, encoding="utf-8", errors="replace")

        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(report["count"], 1)
        self.assertEqual(report["overlaps"][0]["kind"], "sat")
        self.assertEqual(len(report["aabb_candidates"]), 1)

    def test_invalid_top_level_input_exits_two(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "invalid.json"
            input_path.write_text("{}", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(UTILS / "collision_check.py"), str(input_path)],
                check=False,
                capture_output=True, text=True, encoding="utf-8", errors="replace")

        self.assertEqual(result.returncode, 2)
        self.assertIn("输入错误", result.stderr)

    def test_layout_uses_precise_distance_for_rotated_boxes(self):
        payload = {
            "frame": {"width": 300, "height": 300},
            "components": [
                {"id": "A", "x": 50, "y": 50, "w": 100, "h": 10, "rotation": 45},
                {"id": "B", "x": 50, "y": 80, "w": 100, "h": 10, "rotation": 45},
            ],
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "layout.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(UTILS / "layout_check.py"), str(input_path), "--margin", "0"],
                check=False,
                capture_output=True, text=True, encoding="utf-8", errors="replace")

        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(report["ok"])
        self.assertEqual(report["overlaps"], [])
        self.assertGreater(report["min_gap"], 0)

    def test_layout_rejects_invalid_frame(self):
        payload = {"frame": {"width": 0, "height": 300}, "components": []}
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "layout.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(UTILS / "layout_check.py"), str(input_path)],
                check=False,
                capture_output=True, text=True, encoding="utf-8", errors="replace")

        self.assertEqual(result.returncode, 2)
        self.assertIn("输入错误", result.stderr)


if __name__ == "__main__":
    unittest.main()

class SilkTests(unittest.TestCase):
    def test_silkscreen_flags_direction_and_distance(self):
        payload = {
            "frame": {"width": 1170, "height": 825},
            "components": [{"id": "U1", "x": 100, "y": 120, "w": 90, "h": 50, "rotation": 0}],
            "labels": [{"id": "U1.DES", "owner": "U1", "side": "UP", "x": 600, "y": 600, "w": 40, "h": 12}],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
            json.dump(payload, handle)
            path = handle.name
        try:
            result = subprocess.run(
                [sys.executable, str(UTILS / "silkscreen_check.py"), path],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertFalse(report["ok"])
            self.assertEqual(report["bad_side"][0]["side"], "UP")
            self.assertGreater(report["too_far"][0]["distance"], 40)
        finally:
            Path(path).unlink(missing_ok=True)







class DocAuditTests(unittest.TestCase):
    def test_skill_docs_are_consistent(self):
        result = subprocess.run(
            [sys.executable, str(UTILS / "doc_audit.py"), "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        report = json.loads(result.stdout)
        self.assertTrue(report["ok"], json.dumps(report["issues"], ensure_ascii=False))
        self.assertEqual(result.returncode, 0)
