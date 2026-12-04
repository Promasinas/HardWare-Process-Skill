#!/usr/bin/env python3
"""丝印（位号/值文本）可读性与位置校验。

用法：
    python silkscreen_check.py silk.json [--margin 40] [--frame-margin 20]

输入 JSON：
{
  "frame": {"width": 1170, "height": 825},
  "labels": [
    {"id": "U1.DES", "owner": "U1", "side": "N",
     "x": 100, "y": 90, "w": 40, "h": 12}
  ],
  "components": [
    {"id": "U1", "x": 100, "y": 120, "w": 90, "h": 50, "rotation": 0}
  ]
}

校验项：
1. side 必须属于 8 个方向之一：N/NE/E/SE/S/SW/W/NW；
2. 丝印与所属器件距离 <= margin（保持靠近）；
3. 丝印之间不得重叠；
4. 丝印不得覆盖其它器件本体；
5. 丝印不得越出图框安全区。

退出码：0 通过；1 存在问题；2 输入错误。
"""
import json
import math
import os
import sys

# 统一 UTF-8 输出，避免 Windows 控制台默认 GBK 导致跨进程读取乱码
for _stream in (sys.stdout, sys.stderr):
    try:
        if getattr(_stream, "encoding", "").lower() not in ("utf-8", "utf8"):
            _stream.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collision_check import aabb, aabb_overlap  # noqa: E402

DIRECTIONS = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"}


def finite(value, field):
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s 必须是数字" % field)
    if not math.isfinite(out):
        raise ValueError("%s 必须是有限数" % field)
    return out


def load(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def box_distance(a, b):
    ax0, ay0, ax1, ay1 = aabb(a)
    bx0, by0, bx1, by1 = aabb(b)
    dx = max(bx0 - ax1, ax0 - bx1, 0)
    dy = max(by0 - ay1, ay0 - by1, 0)
    return math.hypot(dx, dy)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    margin = 40.0
    frame_margin = 20.0
    try:
        if "--margin" in sys.argv:
            margin = finite(sys.argv[sys.argv.index("--margin") + 1], "margin")
        if "--frame-margin" in sys.argv:
            frame_margin = finite(sys.argv[sys.argv.index("--frame-margin") + 1], "frame-margin")
        data = load(path)
        if not isinstance(data, dict):
            raise ValueError("输入顶层必须是对象")
        frame = data.get("frame") or {}
        width = finite(frame["width"], "frame.width")
        height = finite(frame["height"], "frame.height")
        if width <= 0 or height <= 0:
            raise ValueError("frame 尺寸必须为正数")
        labels_in = data.get("labels")
        if not isinstance(labels_in, list):
            raise ValueError("labels 必须是数组")
        comps_in = data.get("components") or []
        if not isinstance(comps_in, list):
            raise ValueError("components 必须是数组")
    except (OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2

    comps, unchecked = [], []
    for item in comps_in:
        try:
            comps.append({
                "id": str(item["id"]), "x": finite(item["x"], "x"), "y": finite(item["y"], "y"),
                "w": finite(item["w"], "w"), "h": finite(item["h"], "h"),
                "rotation": finite(item.get("rotation", 0), "rotation"),
            })
        except (KeyError, ValueError) as exc:
            unchecked.append({"id": str(item)[:40], "reason": str(exc)})

    labels, too_far, bad_side, out_of_frame = [], [], [], []
    for item in labels_in:
        try:
            lid = str(item["id"])
            owner = str(item["owner"])
            side = str(item.get("side", "")).upper()
            lab = {"id": lid, "owner": owner, "side": side,
                   "x": finite(item["x"], "x"), "y": finite(item["y"], "y"),
                   "w": finite(item["w"], "w"), "h": finite(item["h"], "h")}
        except (KeyError, ValueError) as exc:
            unchecked.append({"id": str(item)[:40], "reason": str(exc)})
            continue
        if side not in DIRECTIONS:
            bad_side.append({"id": lid, "side": side})
        host = next((c for c in comps if c["id"] == owner), None)
        if host is None:
            unchecked.append({"id": lid, "reason": "找不到所属器件 %s" % owner})
        else:
            dist = box_distance(lab, host)
            if dist > margin:
                too_far.append({"id": lid, "owner": owner, "distance": round(dist, 2)})
        x0, y0, x1, y1 = aabb(lab)
        if x0 < frame_margin or y0 < frame_margin or x1 > width - frame_margin or y1 > height - frame_margin:
            out_of_frame.append({"id": lid})
        labels.append(lab)

    label_overlaps = []
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            if aabb_overlap(labels[i], labels[j]):
                label_overlaps.append({"a": labels[i]["id"], "b": labels[j]["id"]})

    covering = []
    for lab in labels:
        for c in comps:
            if c["id"] == lab["owner"]:
                continue
            if aabb_overlap(lab, c):
                covering.append({"label": lab["id"], "component": c["id"]})

    result = {
        "ok": not (too_far or bad_side or label_overlaps or covering or out_of_frame or unchecked),
        "margin": margin,
        "frame_margin": frame_margin,
        "label_count": len(labels),
        "too_far": too_far,
        "bad_side": bad_side,
        "label_overlaps": label_overlaps,
        "covering_components": covering,
        "out_of_frame": out_of_frame,
        "unchecked": unchecked,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

