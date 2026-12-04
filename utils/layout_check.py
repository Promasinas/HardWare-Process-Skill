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

退出码：0 通过；1 存在几何问题或未检查器件；2 输入错误。
"""
import json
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
from collision_check import aabb, exact_violation, finite_float, polygon_distance  # noqa: E402


def load(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    path = sys.argv[1]
    try:
        margin = 40.0
        if "--margin" in sys.argv:
            margin_index = sys.argv.index("--margin")
            margin = finite_float(sys.argv[margin_index + 1], "margin")
        if margin < 0:
            raise ValueError("margin 不得为负数")
        frame_margin = 0.0
        if "--frame-margin" in sys.argv:
            fm_index = sys.argv.index("--frame-margin")
            frame_margin = finite_float(sys.argv[fm_index + 1], "frame-margin")
        if frame_margin < 0:
            raise ValueError("frame-margin 不得为负数")
            raise ValueError("margin 不得为负数")
        known_args = {sys.argv[0], path, "--margin", "--frame-margin"}
        extras = [arg for index, arg in enumerate(sys.argv) if index > 1 and arg not in known_args
                  and not (index > 0 and sys.argv[index - 1] in ("--margin", "--frame-margin"))]
        if extras:
            raise ValueError("未知参数: %s" % " ".join(extras))
        data = load(path)
        if not isinstance(data, dict):
            raise ValueError("输入顶层必须是对象")
    except (OSError, ValueError, IndexError, json.JSONDecodeError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2

    frame = data.get("frame", {})
    try:
        width = finite_float(frame["width"], "frame.width")
        height = finite_float(frame["height"], "frame.height")
        if width <= 0 or height <= 0:
            raise ValueError("frame.width 与 frame.height 必须为正数")
        if not isinstance(data.get("components"), list):
            raise ValueError("components 必须是数组")
    except (KeyError, TypeError, ValueError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2
    keep = frame.get("titleBlockKeepOut") or {}
    try:
        if not isinstance(keep, dict):
            raise TypeError("titleBlockKeepOut 必须是对象")
        keep_bounds = None
        if keep:
            keep_bounds = (
                finite_float(keep["xFrom"], "titleBlockKeepOut.xFrom"),
                finite_float(keep["yFrom"], "titleBlockKeepOut.yFrom"),
            )
    except (KeyError, TypeError, ValueError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2

    comps, unchecked = [], []
    for item in data.get("components", []):
        try:
            cid = str(item.get("id") or item.get("designator"))
            w = finite_float(item["w"], "w")
            h = finite_float(item["h"], "h")
            if w <= 0 or h <= 0:
                unchecked.append({"id": cid, "reason": "宽或高非正数"})
                continue
            comps.append({
                "id": cid,
                "x": finite_float(item["x"], "x"),
                "y": finite_float(item["y"], "y"),
                "w": w,
                "h": h,
                "rotation": finite_float(item.get("rotation", 0), "rotation"),
            })
        except Exception as exc:  # noqa: BLE001
            unchecked.append({"id": str(item)[:40], "reason": str(exc)})

    out_of_frame, in_keepout = [], []
    for c in comps:
        x0, y0, x1, y1 = aabb(c)
        if x0 < frame_margin or y0 < frame_margin or x1 > width - frame_margin or y1 > height - frame_margin:
            out_of_frame.append({
                "id": c["id"],
                "bbox": {"minX": round(x0, 2), "minY": round(y0, 2),
                         "maxX": round(x1, 2), "maxY": round(y1, 2)},
            })
        if keep_bounds is not None:
            kx, ky = keep_bounds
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
            violation = exact_violation(a, b, margin)
            if violation is not None:
                overlaps.append(violation)
            gap = polygon_distance(a, b)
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



