"""utils/matrix_check.py 的单元测试（矩阵布线 + 零交叉）。"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "utils"))

import matrix_check  # noqa: E402


def plan(*wires):
    return {"grid": 20, "L0": 40,
            "wires": [{"net": n, "seg": list(s)} for n, s in wires]}


class MatrixTests(unittest.TestCase):
    def test_clean_pass(self):
        p = plan(("A0_X0_G", (0, 0, 200, 0)),
                 ("A0_Y0_G", (0, 80, 200, 80)),
                 ("A0_X0_G", (100, 0, 100, 40)))
        issues, stats = matrix_check.check(p)
        self.assertTrue(all("不同网络" not in i for i in issues))
        self.assertEqual(stats["crossings"], 0)

    def test_crossing_detected(self):
        p = plan(("A0_X0_G", (0, 0, 200, 0)),
                 ("A0_Y0_G", (100, -40, 100, 40)))
        issues, stats = matrix_check.check(p)
        self.assertEqual(stats["crossings"], 1)
        self.assertTrue(any("相交" in i for i in issues))

    def test_off_grid_detected(self):
        p = plan(("A0_X0_G", (0, 0, 130, 0)))
        issues, _ = matrix_check.check(p)
        self.assertTrue(any("不在 20 网格" in i for i in issues))

    def test_diagonal_detected(self):
        p = plan(("A0_X0_G", (0, 0, 40, 40)))
        issues, _ = matrix_check.check(p)
        self.assertTrue(any("不是水平或垂直" in i for i in issues))

    def test_same_net_overlap_detected(self):
        p = plan(("A0_X0_G", (0, 0, 200, 0)),
                 ("A0_X0_G", (100, 0, 300, 0)))
        issues, _ = matrix_check.check(p)
        self.assertTrue(any("共线重叠" in i for i in issues))


if __name__ == "__main__":
    unittest.main()