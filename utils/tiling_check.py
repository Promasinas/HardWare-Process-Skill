#!/usr/bin/env python3
"""二分铺砌与行式布线校验。

用法：
    python utils/tiling_check.py --input plan.json [--mode tiling|rows|all] [--json]

输入 plan.json：
{
  "sheet": {"x0": 60, "y0": 60, "x1": 1110, "y1": 765},
  "L0": 40,
  "blocks": [{"id": "B0", "parent": null, "axis": "v", "cut": 585, "rect": [60, 60, 585, 765]}],
  "power_nets": ["PWR0_VBUS0_5V", "GND0_PWR0_G"],
  "rows":   [{"net": "CTRL0_USB0_D+", "y": 700, "x1": 200, "x2": 900,
              "pins": [{"x": 300}, {"x": 800}]}]
}

电源/地网络不得出现在 rows 中：它们逐点就近放锚点，不用横向导线连接。

退出码：0 = ok，1 = 存在问题项，2 = 输入错误。
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import deque

EPS = 1e-6


def _rect(item):
    r = item.get("rect")
    if not isinstance(r, (list, tuple)) or len(r) != 4:
        raise ValueError("block.rect 必须是 [x0, y0, x1, y1]")
    x0, y0, x1, y1 = (float(v) for v in r)
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"block.rect 非法: {r}")
    return x0, y0, x1, y1


def check_tiling(plan):
    """校验铺砌：面积和、两两不重叠、无被包围空隙。"""
    issues = []
    sheet = plan.get("sheet") or {}
    sx0, sy0 = float(sheet.get("x0", 0)), float(sheet.get("y0", 0))
    sx1, sy1 = float(sheet.get("x1", 0)), float(sheet.get("y1", 0))
    sheet_area = (sx1 - sx0) * (sy1 - sy0)
    if sheet_area <= 0:
        raise ValueError("sheet 面积必须为正")

    blocks = plan.get("blocks") or []
    if not blocks:
        raise ValueError("blocks 不能为空")

    rects = [_rect(b) for b in blocks]
    ids = [b.get("id") or f"B{i}" for i, b in enumerate(blocks)]

    total = 0.0
    for i, (x0, y0, x1, y1) in enumerate(rects):
        total += (x1 - x0) * (y1 - y0)
        if x0 < sx0 - EPS or y0 < sy0 - EPS or x1 > sx1 + EPS or y1 > sy1 + EPS:
            issues.append(f"{ids[i]} 越出安全区: {rects[i]}")

    if abs(total - sheet_area) > EPS:
        issues.append(f"块面积和 {total:.3f} != 安全区面积 {sheet_area:.3f}（缺口或重叠）")

    for i in range(len(rects)):
        ax0, ay0, ax1, ay1 = rects[i]
        for j in range(i + 1, len(rects)):
            bx0, by0, bx1, by1 = rects[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > EPS and oy > EPS:
                issues.append(f"{ids[i]} 与 {ids[j]} 内部重叠: {ox:.3f} x {oy:.3f}")

    # 栅格化检查：未被覆盖的单元格若无法到达边界，即为被包围空隙
    l0 = float(plan.get("L0", 40)) or 40.0
    step = max(l0 / 8.0, 2.5)
    nx = max(1, int(round((sx1 - sx0) / step)))
    ny = max(1, int(round((sy1 - sy0) / step)))
    covered = [[False] * nx for _ in range(ny)]
    for (x0, y0, x1, y1) in rects:
        i0 = max(0, int((x0 - sx0) / step))
        i1 = min(nx, int(round((x1 - sx0) / step)))
        j0 = max(0, int((y0 - sy0) / step))
        j1 = min(ny, int(round((y1 - sy0) / step)))
        for j in range(j0, j1):
            row = covered[j]
            for i in range(i0, i1):
                row[i] = True

    seen = [[False] * nx for _ in range(ny)]
    q = deque()
    for j in range(ny):
        for i in range(nx):
            if (i in (0, nx - 1) or j in (0, ny - 1)) and not covered[j][i]:
                seen[j][i] = True
                q.append((i, j))
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < ny and not seen[nj][ni] and not covered[nj][ni]:
                seen[nj][ni] = True
                q.append((ni, nj))
    enclosed_cells = [(i, j) for j in range(ny) for i in range(nx) if not covered[j][i] and not seen[j][i]]
    if enclosed_cells:
        issues.append(f"存在被包围空隙 {len(enclosed_cells)} 个栅格（示例 {enclosed_cells[0]}）")

    stats = {
        "blocks": len(blocks),
        "sheet_area": round(sheet_area, 3),
        "block_area_sum": round(total, 3),
        "enclosed_cells": len(enclosed_cells),
    }
    return issues, stats


def check_rows(plan):
    """校验行表：行距为 L0 整数倍、x 覆盖全部引脚、网络唯一。"""
    issues = []
    l0 = float(plan.get("L0", 40)) or 40.0
    rows = plan.get("rows") or []
    if not rows:
        raise ValueError("rows 不能为空")

    power_nets = set(plan.get("power_nets") or [])
    nets = {}
    for r in rows:
        net = r.get("net")
        if net in nets:
            issues.append(f"网络 {net} 出现多条行")
        if net in power_nets:
            issues.append(f"电源/地网络 {net} 不得占用横向导线行，应逐点就近放锚点")
        nets[net] = r
        pins = r.get("pins") or []
        if not pins:
            issues.append(f"{net} 未登记引脚")
            continue
        xs = [float(p["x"]) for p in pins]
        x1, x2 = float(r.get("x1", 0)), float(r.get("x2", 0))
        if x1 > min(xs) + EPS or x2 < max(xs) - EPS:
            issues.append(f"{net} 行范围 [{x1}, {x2}] 未覆盖引脚范围 [{min(xs)}, {max(xs)}]")

    ys = sorted(float(r.get("y", 0)) for r in rows)
    for a, b in zip(ys, ys[1:]):
        d = b - a
        if d <= EPS:
            issues.append(f"行 y 重复: {a}")
            continue
        k = d / l0
        if abs(k - round(k)) > 1e-6:
            issues.append(f"行距 {d:.3f} 不是 L0={l0} 的整数倍")

    stats = {"rows": len(rows), "power_rows": sum(1 for r in rows if r.get("net") in power_nets), "min_pitch": round(min((b - a) for a, b in zip(ys, ys[1:])), 3) if len(ys) > 1 else None}
    return issues, stats


def main(argv=None):
    ap = argparse.ArgumentParser(description="二分铺砌与行式布线校验")
    ap.add_argument("--input", required=True, help="plan.json 路径")
    ap.add_argument("--mode", default="all", choices=["tiling", "rows", "all"])
    ap.add_argument("--json", action="store_true", help="只输出 JSON")
    args = ap.parse_args(argv)

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            plan = json.load(f)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"读取输入失败: {exc}"}, ensure_ascii=False))
        return 2

    issues, stats = [], {}
    try:
        if args.mode in ("tiling", "all"):
            i, s = check_tiling(plan)
            issues += i
            stats["tiling"] = s
        if args.mode in ("rows", "all"):
            i, s = check_rows(plan)
            issues += i
            stats["rows"] = s
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"校验失败: {exc}"}, ensure_ascii=False))
        return 2

    result = {"ok": not issues, "mode": args.mode, "issues": issues, "stats": stats}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"模式: {args.mode}  结论: {'通过' if result['ok'] else '不通过'}")
        for it in issues:
            print(f"  - {it}")
        print(json.dumps(stats, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())