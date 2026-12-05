#!/usr/bin/env python3
"""矩阵布线与零交叉校验。

用法：
    python utils/matrix_check.py --input wires.json [--json]

输入：
{
  "grid": 20,
  "L0": 40,
  "wires": [
    {"net": "CTRL0_USB0_D+", "seg": [x1, y1, x2, y2]},
    {"net": "PWR0_VIN0_12V", "seg": [x1, y1, x2, y2]}
  ]
}

校验：
1. 每条线段必须水平或垂直；
2. 端点必须落在 grid 的整数倍上（矩阵格点）；
3. 不同网络的线段不得相交、不得共线重叠（交叉数必须为 0）；
4. 同网络不得共线重叠。

退出码：0 通过，1 存在问题项，2 输入错误。
"""
from __future__ import annotations

import argparse
import json
import sys

EPS = 1e-6


def _seg(w):
    s = w.get("seg")
    if not isinstance(s, (list, tuple)) or len(s) != 4:
        raise ValueError("seg 必须是 [x1, y1, x2, y2]")
    x1, y1, x2, y2 = (float(v) for v in s)
    return x1, y1, x2, y2


def _on_grid(v, g):
    k = v / g
    return abs(k - round(k)) < 1e-9


def _contact(a, b):
    """返回 (kind, point)；kind in {None, 'cross', 'overlap'}。"""
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    a_h = abs(ay1 - ay2) < EPS
    b_h = abs(by1 - by2) < EPS
    if a_h and b_h:
        if abs(ay1 - by1) > EPS:
            return None, None
        lo = max(min(ax1, ax2), min(bx1, bx2))
        hi = min(max(ax1, ax2), max(bx1, bx2))
        if hi - lo > EPS:
            return "overlap", (lo, ay1)
        if abs(hi - lo) < EPS:
            return "touch", (lo, ay1)
        return None, None
    if (not a_h) and (not b_h):
        if abs(ax1 - bx1) > EPS:
            return None, None
        lo = max(min(ay1, ay2), min(by1, by2))
        hi = min(max(ay1, ay2), max(by1, by2))
        if hi - lo > EPS:
            return "overlap", (ax1, lo)
        if abs(hi - lo) < EPS:
            return "touch", (ax1, lo)
        return None, None
    # 一横一竖
    h, v = (a, b) if a_h else (b, a)
    hx1, hy1, hx2, _ = h
    vx1, vy1, _, vy2 = v
    if min(hx1, hx2) - EPS <= vx1 <= max(hx1, hx2) + EPS and \
       min(vy1, vy2) - EPS <= hy1 <= max(vy1, vy2) + EPS:
        return "cross", (vx1, hy1)
    return None, None


def check(plan):
    issues = []
    g = float(plan.get("grid", 20)) or 20.0
    wires = plan.get("wires") or []
    if not wires:
        raise ValueError("wires 不能为空")
    segs = []
    for i, w in enumerate(wires):
        s = _seg(w)
        x1, y1, x2, y2 = s
        if abs(x1 - x2) > EPS and abs(y1 - y2) > EPS:
            issues.append(f"第{i+1}段不是水平或垂直线: {s}")
        if not (_on_grid(x1, g) and _on_grid(y1, g) and _on_grid(x2, g) and _on_grid(y2, g)):
            issues.append(f"第{i+1}段端点不在 {g:g} 网格上: {s}")
        segs.append((w.get("net"), s, i))

    crossings = 0
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            na, sa, ia = segs[i]
            nb, sb, ib = segs[j]
            kind, pt = _contact(sa, sb)
            if kind is None:
                continue
            if na == nb:
                if kind == "overlap":
                    issues.append(f"同网络 {na} 第{ia+1}/{ib+1}段共线重叠于 {pt}")
                continue
            crossings += 1
            label = "相交" if kind == "cross" else ("共线重叠" if kind == "overlap" else "端点接触")
            issues.append(f"不同网络 {na} 与 {nb} 在第{ia+1}/{ib+1}段{label}于 {pt}")

    stats = {"wires": len(wires), "crossings": crossings, "grid": g}
    return issues, stats


def main(argv=None):
    ap = argparse.ArgumentParser(description="矩阵布线与零交叉校验")
    ap.add_argument("--input", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        plan = json.load(open(args.input, encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"读取输入失败: {exc}"}, ensure_ascii=False))
        return 2
    try:
        issues, stats = check(plan)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"校验失败: {exc}"}, ensure_ascii=False))
        return 2
    res = {"ok": not issues, "issues": issues, "stats": stats}
    if args.json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print(f"结论: {'通过' if res['ok'] else '不通过'}")
        for it in issues:
            print("  -", it)
        print(json.dumps(stats, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())