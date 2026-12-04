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
     "overlaps": [{"a": str, "b": str, "kind": "aabb"|"sat"|"clearance",
                   "intersection": {...}, "overlap_area": float,
                   "gap": float, "direction": str}],
     "aabb_candidates": [{"a": str, "b": str}],
     "unchecked": [{"id": str, "reason": str}]}

退出码：0 无几何违规；1 存在重叠、间距违规或未检查器件；2 输入错误。
"""
import json
import math
import sys

# 统一 UTF-8 输出，避免 Windows 控制台默认 GBK 导致跨进程读取乱码
for _stream in (sys.stdout, sys.stderr):
    try:
        if getattr(_stream, "encoding", "").lower() not in ("utf-8", "utf8"):
            _stream.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


def finite_float(value, field):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("%s 必须是有限数字" % field)
    return number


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
            try:
                margin = finite_float(argv[i + 1], "margin")
            except ValueError as exc:
                raise ValueError("margin 必须是数字") from exc
            i += 2
        elif argv[i] == "--mode" and i + 1 < len(argv):
            mode = argv[i + 1]; i += 2
        else:
            print("未知参数: %s" % argv[i], file=sys.stderr); sys.exit(2)
    if mode not in ("both", "aabb", "sat"):
        raise ValueError("mode 只能是 both / aabb / sat")
    if margin < 0:
        raise ValueError("margin 不得为负数")
    return path, margin, mode


def load_boxes(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if isinstance(data, list):
        raw = data
    elif isinstance(data, dict) and isinstance(data.get("boxes"), list):
        raw = data["boxes"]
    else:
        raise ValueError("输入必须是数组，或包含 boxes 数组的对象")
    boxes, unchecked = [], []
    for item in raw:
        try:
            if not isinstance(item, dict):
                raise TypeError("器件条目必须是对象")
            bid = str(item.get("id") or item.get("designator"))
            if bid == "None":
                raise ValueError("缺少 id 或 designator")
            if "minX" in item:
                minx = finite_float(item["minX"], "minX")
                miny = finite_float(item["minY"], "minY")
                maxx = finite_float(item["maxX"], "maxX")
                maxy = finite_float(item["maxY"], "maxY")
                w, h = maxx - minx, maxy - miny
                cx, cy = minx, miny
            else:
                cx = finite_float(item["x"], "x")
                cy = finite_float(item["y"], "y")
                w = finite_float(item["w"], "w")
                h = finite_float(item["h"], "h")
            rot = finite_float(item.get("rotation", 0), "rotation")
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
    # margin 表示两个器件之间要求的总间距，因此各向外扩张一半。
    padding = margin / 2.0
    ax0, ay0, ax1, ay1 = aabb(a, padding)
    bx0, by0, bx1, by1 = aabb(b, padding)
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


def point_segment_distance(point, start, end):
    """点到线段的欧氏距离。"""
    px, py = point
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    length_sq = dx * dx + dy * dy
    if length_sq == 0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / length_sq
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def polygon_distance(a, b):
    """两个旋转矩形的精确最小间距；重叠或接触时为 0。"""
    if sat_overlap(a, b) is not None:
        return 0.0
    pa, pb = corners(a), corners(b)
    distances = []
    for point in pa:
        for i in range(len(pb)):
            distances.append(point_segment_distance(point, pb[i], pb[(i + 1) % len(pb)]))
    for point in pb:
        for i in range(len(pa)):
            distances.append(point_segment_distance(point, pa[i], pa[(i + 1) % len(pa)]))
    return min(distances)


def exact_violation(a, b, margin):
    """返回真实重叠或间距违规；无违规返回 None。"""
    sat = sat_overlap(a, b)
    if sat is not None:
        inter = aabb_overlap(a, b)
        return {
            "a": a["id"], "b": b["id"], "kind": "sat",
            "intersection": inter,
            "overlap_area": 0.0 if inter is None else round(inter["w"] * inter["h"], 3),
            "gap": -round(sat["minOverlap"], 3),
            "direction": direction_of(a, b),
        }
    gap = polygon_distance(a, b)
    if margin > 0 and gap < margin:
        return {
            "a": a["id"], "b": b["id"], "kind": "clearance",
            "intersection": None,
            "overlap_area": 0.0,
            "gap": round(gap, 3),
            "direction": direction_of(a, b),
        }
    return None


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
    try:
        path, margin, mode = parse_args(sys.argv[1:])
        boxes, unchecked = load_boxes(path)
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2
    overlaps = []
    aabb_candidates = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            inter = aabb_overlap(a, b, margin)
            if inter is not None:
                aabb_candidates.append({"a": a["id"], "b": b["id"]})
            if mode == "aabb" and inter is not None:
                overlaps.append({
                    "a": a["id"], "b": b["id"], "kind": "aabb",
                    "intersection": inter,
                    "overlap_area": round(inter["w"] * inter["h"], 3),
                    "gap": 0.0,
                    "direction": direction_of(a, b),
                })
            elif mode == "sat" or (mode == "both" and inter is not None):
                violation = exact_violation(a, b, margin)
                if violation is not None:
                    overlaps.append(violation)
    result = {
        "ok": len(overlaps) == 0 and len(unchecked) == 0,
        "mode": mode,
        "margin": margin,
        "count": len(overlaps),
        "overlaps": overlaps,
        "aabb_candidates": aabb_candidates,
        "unchecked": unchecked,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

