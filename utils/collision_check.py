#!/usr/bin/env python3
"""碰撞检测工具：AABB 初筛 + SAT 精分析。

用法：
    python collision_check.py boxes.json [--margin 0] [--mode both|aabb|sat]

输入 JSON：
    {"boxes": [
        {"id": "U1", "x": 100, "y": 200, "w": 50, "h": 30, "rotation": 0},
        ...
    ]}
    x/y 为左上角坐标（与立创原理图坐标系一致，y 向下），w/h 为宽高，rotation 为角度。

输出 JSON：
    {"ok": bool, "mode": str, "margin": float, "count": int,
     "overlaps": [{"a": str, "b": str, "kind": "aabb"|"sat",
                   "intersection": {...}, "overlap_area": float,
                   "gap": float, "direction": str}],
     "unchecked": [{"id": str, "reason": str}]}

退出码：0 无碰撞；1 存在碰撞；2 输入错误。
"""
import json
import math
import sys


def parse_args(argv):
    if not argv:
        print(__doc__)
        sys.exit(2)
    path = argv[0]
    margin = 0.0
    mode = "both"
    i = 1
    while i < len(argv):
        if argv[i] == "--margin" and i + 1 < len(argv):
            margin = float(argv[i + 1]); i += 2
        elif argv[i] == "--mode" and i + 1 < len(argv):
            mode = argv[i + 1]; i += 2
        else:
            print("未知参数: %s" % argv[i], file=sys.stderr); sys.exit(2)
    if mode not in ("both", "aabb", "sat"):
        print("mode 只能是 both / aabb / sat", file=sys.stderr); sys.exit(2)
    return path, margin, mode


def load_boxes(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    raw = data.get("boxes", data if isinstance(data, list) else [])
    boxes, unchecked = [], []
    for item in raw:
        try:
            bid = str(item.get("id") or item.get("designator"))
            if "minX" in item:
                minx, miny = float(item["minX"]), float(item["minY"])
                maxx, maxy = float(item["maxX"]), float(item["maxY"])
                w, h = maxx - minx, maxy - miny
                cx, cy = minx, miny
            else:
                cx, cy = float(item["x"]), float(item["y"])
                w, h = float(item["w"]), float(item["h"])
            rot = float(item.get("rotation", 0))
            if w <= 0 or h <= 0:
                unchecked.append({"id": bid, "reason": "宽或高非正数"})
                continue
            boxes.append({"id": bid, "x": cx, "y": cy, "w": w, "h": h, "rotation": rot})
        except Exception as exc:  # noqa: BLE001
            unchecked.append({"id": str(item)[:40], "reason": "字段缺失或类型错误: %s" % exc})
    return boxes, unchecked


def aabb(box, margin=0.0):
    """轴对齐包围盒；旋转矩形按旋转后的外接框计算。"""
    rot = box.get("rotation", 0) or 0
    if abs(rot) < 1e-9:
        x0, y0 = box["x"], box["y"]
        x1, y1 = box["x"] + box["w"], box["y"] + box["h"]
    else:
        pts = corners(box)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
    return x0 - margin, y0 - margin, x1 + margin, y1 + margin


def aabb_overlap(a, b, margin=0.0):
    ax0, ay0, ax1, ay1 = aabb(a, margin)
    bx0, by0, bx1, by1 = aabb(b, margin)
    ix0, iy0 = max(ax0, bx0), max(ay0, by0)
    ix1, iy1 = min(ax1, bx1), min(ay1, by1)
    if ix0 >= ix1 or iy0 >= iy1:
        return None
    return {"minX": ix0, "minY": iy0, "maxX": ix1, "maxY": iy1,
            "w": ix1 - ix0, "h": iy1 - iy0}


def corners(box):
    cx = box["x"] + box["w"] / 2.0
    cy = box["y"] + box["h"] / 2.0
    hw, hh = box["w"] / 2.0, box["h"] / 2.0
    rad = math.radians(box.get("rotation", 0))
    cos, sin = math.cos(rad), math.sin(rad)
    pts = []
    for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        pts.append((cx + dx * cos - dy * sin, cy + dx * sin + dy * cos))
    return pts


def project(points, axis):
    vals = [p[0] * axis[0] + p[1] * axis[1] for p in points]
    return min(vals), max(vals)


def sat_overlap(a, b, margin=0.0):
    pa, pb = corners(a), corners(b)
    if margin:
        # 用扩张后的 AABB 近似 margin：直接在 AABB 上判一次
        if aabb_overlap(a, b, margin) is None:
            return None
    edges = []
    for poly in (pa, pb):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            edges.append((-(y2 - y1), x2 - x1))
    min_overlap = None
    for ax, ay in edges:
        length = math.hypot(ax, ay)
        if length == 0:
            continue
        axis = (ax / length, ay / length)
        a0, a1 = project(pa, axis)
        b0, b1 = project(pb, axis)
        overlap = min(a1, b1) - max(a0, b0)
        if overlap <= 0:
            return None
        min_overlap = overlap if min_overlap is None else min(min_overlap, overlap)
    return {"minOverlap": min_overlap}


def direction_of(a, b):
    acx = a["x"] + a["w"] / 2.0
    acy = a["y"] + a["h"] / 2.0
    bcx = b["x"] + b["w"] / 2.0
    bcy = b["y"] + b["h"] / 2.0
    dx, dy = bcx - acx, bcy - acy
    vertical = "lower" if dy > 0 else "upper"
    horizontal = "right" if dx > 0 else "left"
    if abs(dx) >= abs(dy):
        return horizontal
    return vertical


def main():
    path, margin, mode = parse_args(sys.argv[1:])
    boxes, unchecked = load_boxes(path)
    overlaps = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            inter = aabb_overlap(a, b, margin)
            if inter is None:
                continue
            if mode in ("both", "aabb"):
                overlaps.append({
                    "a": a["id"], "b": b["id"], "kind": "aabb",
                    "intersection": inter,
                    "overlap_area": round(inter["w"] * inter["h"], 3),
                    "gap": 0.0,
                    "direction": direction_of(a, b),
                })
            if mode in ("both", "sat"):
                sat = sat_overlap(a, b, margin)
                if sat is not None:
                    overlaps.append({
                        "a": a["id"], "b": b["id"], "kind": "sat",
                        "intersection": inter,
                        "overlap_area": round(inter["w"] * inter["h"], 3),
                        "gap": -round(sat["minOverlap"], 3),
                        "direction": direction_of(a, b),
                    })
    result = {
        "ok": len(overlaps) == 0 and len(unchecked) == 0,
        "mode": mode,
        "margin": margin,
        "count": len(overlaps),
        "overlaps": overlaps,
        "unchecked": unchecked,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())


