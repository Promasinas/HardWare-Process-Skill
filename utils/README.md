# utils 工具集

## 目标

用可编程执行的校验工具替代或补充 agent 的人工审查，使结论稳定、可复现、与执行模型无关。

本目录存放**可编程执行的校验工具**。

## 设计原则

- 只依赖 Python 3 标准库，无需安装第三方包；
- 输入输出均为 JSON，便于任何 agent 或脚本调用；
- 退出码语义固定：`0` 通过、`1` 发现问题、`2` 输入错误；
- 同一输入必然得到同一输出，不依赖模型判断。

## collision_check.py

碰撞与安全间距检测，用于原理图器件排版校验。

### 两阶段算法

| 阶段 | 算法 | 作用 |
| --- | --- | --- |
| 初筛 | AABB（轴对齐包围盒，旋转矩形取旋转后外接框） | 快速排除明显不相交的器件对 |
| 精分析 | SAT（分离轴定理，支持旋转矩形） | 排除 AABB 假阳性，给出真实最小重叠量 |

- `--mode aabb`：只做初筛，速度快，可能有假阳性；
- `--mode sat`：只做精分析；
- `--mode both`（默认）：两阶段都报，便于对比；
- `--margin N`：安全间距，单位为原理图坐标单位（10mil）；器件间距小于 N 时判为违规。

### 输入格式

```json
{
  "boxes": [
    {"id": "U1", "x": 100, "y": 200, "w": 90, "h": 50, "rotation": 0},
    {"id": "C1", "x": 150, "y": 220, "w": 21, "h": 12, "rotation": 0}
  ]
}
```

- `x` / `y` 为左上角坐标（与立创原理图坐标系一致，y 向下）；
- `w` / `h` 为宽高；
- `rotation` 为旋转角度（度，顺时针）；
- 也接受 `minX/minY/maxX/maxY` 形式。

### 输出格式

```json
{
  "ok": false,
  "mode": "both",
  "margin": 0,
  "count": 1,
  "overlaps": [
    {"a": "U1", "b": "C1", "kind": "aabb",
     "intersection": {"minX": 150, "minY": 220, "maxX": 171, "maxY": 232, "w": 21, "h": 12},
     "overlap_area": 252, "gap": 0, "direction": "right"}
  ],
  "unchecked": []
}
```

- `ok` 为 `true` 当且仅当无重叠且 `unchecked` 为空；
- `unchecked` 非空表示有器件未能参与检测（缺字段、宽高非正），**不得据此判定通过**。

### 用法示例

```bash
python utils/collision_check.py boxes.json --margin 40 --mode both
```

## 与流程的关系

- 步骤 06 的排版校验必须调用本工具，结果作为结构化证据写入产物；
- agent 的目视判断只能作为辅助，不得替代工具结论（见宪章 C-15）。

## layout_check.py

原理图版面精细化校验，在 `collision_check.py` 之上增加图框与禁入区判定。

### 检查项

| 检查 | 说明 |
| --- | --- |
| 越框 | 器件包围盒是否超出图框 `0..width x 0..height` |
| 标题栏禁入区 | 器件是否进入右下角禁入区（参数由输入给出） |
| 碰撞 | 复用 AABB 初筛 + SAT 精分析 |
| 最小间距 | 输出全场器件的最小间距，便于判断可读性 |

### 输入格式

```json
{
  "frame": {"width": 1170, "height": 825,
            "titleBlockKeepOut": {"xFrom": 910, "yFrom": 735}},
  "components": [
    {"id": "U1", "x": 100, "y": 200, "w": 90, "h": 50, "rotation": 0}
  ]
}
```

### 用法示例

```bash
python utils/layout_check.py layout.json --margin 40
```

### 判定规则

- `ok` 为 `true` 当且仅当无碰撞、无越框、无禁入区侵入、`unchecked` 为空；
- 步骤 07 的布局校验必须调用本工具，结论以工具输出为准。

