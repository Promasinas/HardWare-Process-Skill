#!/usr/bin/env python3
"""原理图版面精细化校验：越框 + 标题栏禁入区 + 碰撞 + 间距。

用法：
    python layout_check.py layout.json [--margin 40]

输入 JSON：
{
  "frame": {"width": 1170, "height": 825,
            "titleBlockKeepOut": {"xFrom": 910, "yFrom": 735}},
  "components": [
    {"id": "U1", "x": 100, "y": 200, "w": 90, "h": 50, "rotation": 0}
  ]
}

输出 JSON：
{"ok": bool, "margin": float,
 "overlaps": [...], "out_of_frame": [...], "in_keepout": [...],
 "min_gap": float|null, "unchecked": [...]}

退出码：0 通过；1 存在问题；2 输入错误。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collision_check import aabb, aabb_overlap, sat_overlap, corners  # noqa: E402


def load(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = sys.argv[1]
    margin = 40.0
    if "--margin" in sys.argv:
        margin = float(sys.argv[sys.argv.index("--margin") + 1])
    frame_margin = 20.0
    if "--frame-margin" in sys.argv:
        frame_margin = float(sys.argv[sys.argv.index("--frame-margin") + 1])
    try:
        data = load(path)
    except Exception as exc:  # noqa: BLE001
        print("输入错误: %s" % exc, file=sys.stderr)
        sys.exit(2)

    frame = data.get("frame", {})
    width = float(frame.get("width", 0))
    height = float(frame.get("height", 0))
    keep = frame.get("titleBlockKeepOut") or {}

    comps, unchecked = [], []
    for item in data.get("components", []):
        try:
            cid = str(item.get("id") or item.get("designator"))
            w, h = float(item["w"]), float(item["h"])
            if w <= 0 or h <= 0:
                unchecked.append({"id": cid, "reason": "宽或高非正数"})
                continue
            comps.append({
                "id": cid, "x": float(item["x"]), "y": float(item["y"]),
                "w": w, "h": h, "rotation": float(item.get("rotation", 0)),
            })
        except Exception as exc:  # noqa: BLE001
            unchecked.append({"id": str(item)[:40], "reason": str(exc)})

    out_of_frame, in_keepout = [], []
    for c in comps:
        x0, y0, x1, y1 = aabb(c)
        if width and height:
            if x0 < frame_margin or y0 < frame_margin or x1 > width - frame_margin or y1 > height - frame_margin:
                out_of_frame.append({
                    "id": c["id"],
                    "bbox": {"minX": round(x0, 2), "minY": round(y0, 2),
                             "maxX": round(x1, 2), "maxY": round(y1, 2)},
                })
        if keep:
            kx = float(keep.get("xFrom", 1e18))
            ky = float(keep.get("yFrom", 1e18))
            if x1 > kx and y1 > ky:
                in_keepout.append({
                    "id": c["id"],
                    "bbox": {"minX": round(x0, 2), "minY": round(y0, 2),
                             "maxX": round(x1, 2), "maxY": round(y1, 2)},
                })

    overlaps = []
    min_gap = None
    for i in range(len(comps)):
        for j in range(i + 1, len(comps)):
            a, b = comps[i], comps[j]
            inter = aabb_overlap(a, b, margin)
            if inter is not None:
                sat = sat_overlap(a, b, margin)
                overlaps.append({
                    "a": a["id"], "b": b["id"],
                    "kind": "sat" if sat is not None else "aabb-only",
                    "intersection": {k: round(v, 2) for k, v in inter.items()},
                })
            # 估算最近间距（轴对齐近似）
            ax0, ay0, ax1, ay1 = aabb(a)
            bx0, by0, bx1, by1 = aabb(b)
            dx = max(bx0 - ax1, ax0 - bx1, 0)
            dy = max(by0 - ay1, ay0 - by1, 0)
            gap = (dx * dx + dy * dy) ** 0.5
            min_gap = gap if min_gap is None else min(min_gap, gap)

    result = {
        "ok": not overlaps and not out_of_frame and not in_keepout and not unchecked,
        "margin": margin,
        "frame_margin": frame_margin,
        "overlaps": overlaps,
        "out_of_frame": out_of_frame,
        "in_keepout": in_keepout,
        "min_gap": None if min_gap is None else round(min_gap, 2),
        "unchecked": unchecked,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

