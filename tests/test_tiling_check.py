"""utils/tiling_check.py 的单元测试（二分铺砌 + 行式布线）。"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "utils"))

import tiling_check  # noqa: E402


def sheet_plan(blocks, rows=None):
    return {
        "sheet": {"x0": 0, "y0": 0, "x1": 100, "y1": 100},
        "L0": 40,
        "blocks": blocks,
        "rows": rows or [],
    }


def b(id_, rect):
    return {"id": id_, "rect": rect}


class TilingTests(unittest.TestCase):
    def test_quadrants_pass(self):
        plan = sheet_plan([
            b("B0", [0, 0, 50, 50]), b("B1", [50, 0, 100, 50]),
            b("B2", [0, 50, 50, 100]), b("B3", [50, 50, 100, 100]),
        ])
        issues, stats = tiling_check.check_tiling(plan)
        self.assertEqual(issues, [])
        self.assertEqual(stats["blocks"], 4)
        self.assertAlmostEqual(stats["block_area_sum"], stats["sheet_area"])

    def test_overlap_detected(self):
        plan = sheet_plan([
            b("B0", [0, 0, 60, 100]), b("B1", [50, 0, 100, 100]),
            b("B2", [0, 0, 0.1, 0.1]),
        ])
        issues, _ = tiling_check.check_tiling(plan)
        self.assertTrue(any("内部重叠" in i for i in issues))

    def test_enclosed_hole_detected(self):
        plan = sheet_plan([
            b("A", [0, 0, 100, 40]), b("B", [0, 60, 100, 100]),
            b("C", [0, 40, 40, 60]), b("D", [60, 40, 100, 60]),
            b("E", [0, 0, 20, 20]),
        ])
        issues, stats = tiling_check.check_tiling(plan)
        self.assertTrue(any("被包围空隙" in i for i in issues))
        self.assertGreater(stats["enclosed_cells"], 0)

    def test_out_of_sheet_detected(self):
        plan = sheet_plan([b("B0", [-10, 0, 50, 100]), b("B1", [50, 0, 100, 100]),
                           b("B2", [0, 0, 50, 0.1])])
        issues, _ = tiling_check.check_tiling(plan)
        self.assertTrue(any("越出安全区" in i for i in issues))


class RowTests(unittest.TestCase):
    def _row(self, net, y, x1, x2, xs):
        return {"net": net, "y": y, "x1": x1, "x2": x2, "pins": [{"x": x} for x in xs]}

    def test_valid_rows_pass(self):
        rows = [self._row("PWR0_VBUS0_5V", 40, 10, 90, [20, 80]),
                self._row("CTRL0_USB0_D+", 80, 10, 90, [15, 85])]
        issues, stats = tiling_check.check_rows(sheet_plan([b("B0", [0, 0, 100, 100])], rows))
        self.assertEqual(issues, [])
        self.assertEqual(stats["rows"], 2)

    def test_pitch_not_multiple_fails(self):
        rows = [self._row("A0_AA0_X", 40, 0, 100, [50]),
                self._row("A0_AA0_Y", 100, 0, 100, [50])]
        issues, _ = tiling_check.check_rows(sheet_plan([b("B0", [0, 0, 100, 100])], rows))
        self.assertTrue(any("整数倍" in i for i in issues))

    def test_coverage_short_fails(self):
        rows = [self._row("A0_AA0_X", 40, 20, 60, [10, 90])]
        issues, _ = tiling_check.check_rows(sheet_plan([b("B0", [0, 0, 100, 100])], rows))
        self.assertTrue(any("未覆盖引脚范围" in i for i in issues))

    def test_power_net_row_fails(self):
        rows = [self._row("GND0_PWR0_G", 40, 0, 100, [50])]
        plan = sheet_plan([b("B0", [0, 0, 100, 100])], rows)
        plan["power_nets"] = ["GND0_PWR0_G"]
        issues, stats = tiling_check.check_rows(plan)
        self.assertTrue(any("不得占用横向导线行" in i for i in issues))
        self.assertEqual(stats["power_rows"], 1)

    def test_duplicate_net_fails(self):
        rows = [self._row("A0_AA0_X", 40, 0, 100, [50]),
                self._row("A0_AA0_X", 80, 0, 100, [50])]
        issues, _ = tiling_check.check_rows(sheet_plan([b("B0", [0, 0, 100, 100])], rows))
        self.assertTrue(any("出现多条行" in i for i in issues))


class CliTests(unittest.TestCase):
    def test_cli_exit_codes(self):
        good = sheet_plan([b("B0", [0, 0, 100, 100])],
                          [{"net": "A0_AA0_X", "y": 40, "x1": 0, "x2": 100, "pins": [{"x": 50}]}])
        bad = sheet_plan([b("B0", [0, 0, 60, 100]), b("B1", [50, 0, 100, 100])])
        with tempfile.TemporaryDirectory() as td:
            gp, bp = os.path.join(td, "good.json"), os.path.join(td, "bad.json")
            with open(gp, "w", encoding="utf-8") as f:
                json.dump(good, f)
            with open(bp, "w", encoding="utf-8") as f:
                json.dump(bad, f)
            self.assertEqual(tiling_check.main(["--input", gp, "--mode", "tiling", "--json"]), 0)
            self.assertEqual(tiling_check.main(["--input", bp, "--mode", "tiling", "--json"]), 1)


if __name__ == "__main__":
    unittest.main()