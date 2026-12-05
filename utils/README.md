# utils 工具集

## 目标

用可编程执行的校验工具替代或补充 agent 的人工审查，使结论稳定、可复现、与执行模型无关。

本目录存放**可编程执行的校验工具**。

## 设计原则

- 只依赖 Python 3 标准库，无需安装第三方包；
- 输入输出均为 JSON，便于任何 agent 或脚本调用；
- 退出码语义固定：`0` 通过、`1` 发现几何问题或存在未检查器件、`2` 输入错误；
- 同一输入必然得到同一输出，不依赖模型判断。

## collision_check.py

碰撞与安全间距检测，用于原理图器件排版校验。

### 两阶段算法

| 阶段 | 算法 | 作用 |
| --- | --- | --- |
| 初筛 | AABB（轴对齐包围盒，旋转矩形取旋转后外接框） | 快速排除明显不相交的器件对 |
| 精分析 | SAT + 多边形最小距离（支持旋转矩形） | 排除 AABB 假阳性，判定真实重叠与安全间距 |

- `--mode aabb`：只做初筛，速度快，可能有假阳性；
- `--mode sat`：只做精分析；
- `--mode both`（默认）：AABB 只作粗筛，`overlaps` 仅报告精判后的真实违规；粗筛候选另列在 `aabb_candidates`；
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
    {"a": "U1", "b": "C1", "kind": "sat",
     "intersection": {"minX": 150, "minY": 220, "maxX": 171, "maxY": 232, "w": 21, "h": 12},
     "overlap_area": 252, "gap": -12, "direction": "right"}
  ],
  "aabb_candidates": [{"a": "U1", "b": "C1"}],
  "unchecked": []
}
```

- `kind=sat` 表示真实重叠，负 `gap` 为最小重叠量；`kind=clearance` 表示未重叠但实际间距小于 `margin`，正 `gap` 为实际间距；
- `ok` 为 `true` 当且仅当无真实重叠、无间距违规且 `unchecked` 为空；
- `unchecked` 非空表示有器件未能参与检测（缺字段、宽高非正），**不得据此判定通过**。

### 用法示例

```bash
python utils/collision_check.py boxes.json --margin 40 --mode both
```

## 与流程的关系

- 步骤 07 的布局校验必须调用本工具，结果作为结构化证据写入产物；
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

## silkscreen_check.py

丝印（位号/值文本）可读性与位置校验。

### 检查项

| 检查 | 说明 |
| --- | --- |
| 方向合法 | `side` 必须属于 N/NE/E/SE/S/SW/W/NW 八个方向 |
| 靠近元件 | 丝印与所属器件包围盒距离 ≤ `--margin`（默认 40） |
| 互不重叠 | 丝印之间不得重叠 |
| 不压器件 | 丝印不得覆盖其它器件本体 |
| 不越界 | 丝印须落在图框安全区内（`--frame-margin`，默认 20） |

### 输入格式

```json
{
  "frame": {"width": 1170, "height": 825},
  "components": [{"id": "U1", "x": 100, "y": 120, "w": 90, "h": 50, "rotation": 0}],
  "labels": [{"id": "U1.DES", "owner": "U1", "side": "N", "x": 120, "y": 100, "w": 40, "h": 12}]
}
```

### 用法

```bash
python utils/silkscreen_check.py silk.json --margin 40 --frame-margin 20
```

`ok` 为 true 且 `unchecked` 为空才可判通过。

## connection_audit.py

器件连接方式审核，是步骤 07 校核的第一对象。

| 判定 | 说明 |
| --- | --- |
| 就近直连用标签 | `adjacent=true` 但 `method=label` → 违规 |
| 电源用标签 | 电源网络 `method=label` → 违规 |
| 地用标签 | 地网络 `method=label` → 违规 |
| 缺符号 | 电源/地网络没有对应符号 → 违规 |

输入示例见 `utils/sample_connections.json`；`ok` 为 true 才可判通过。

## doc_audit.py

skill 文档一致性审计，修改任何规范文档后必须运行。

| 检查 | 说明 |
| --- | --- |
| 目标章节 | 每个 .md 必须含 `## 目标` |
| 编号连续 | `rules.md` 的 M/S、`spec.md/subspec.md` 的 P/E/V/A 必须从 1 连续 |
| 结构一致 | spec 结构块声明的子步骤目录必须存在，反之亦然 |
| 陈旧引用 | 不得残留 `doc_audit.py` 中 `STALE` 列表登记的旧路径 |

```bash
python utils/doc_audit.py            # 人类可读
python utils/doc_audit.py --json     # 仅 JSON
```

`ok` 为 true 才可提交文档变更。


## tiling_check.py

二分铺砌与行式布线校验，用于步骤 07。

```bash
python utils/tiling_check.py --input plan.json               # 铺砌 + 行表一起校验
python utils/tiling_check.py --input plan.json --mode tiling # 只校验铺砌
python utils/tiling_check.py --input plan.json --mode rows   # 只校验行表
python utils/tiling_check.py --input plan.json --json        # 只输出 JSON
```

### 输入

```json
{
  "sheet": {"x0": 60, "y0": 60, "x1": 1110, "y1": 765},
  "L0": 40,
  "blocks": [{"id": "B0", "parent": null, "axis": "v", "cut": 585, "rect": [60, 60, 585, 765]}],
  "power_nets": ["PWR0_VIN0_12V", "GND0_PWR0_G"],
  "rows": [{"net": "CTRL0_USB0_D+", "y": 700, "x1": 200, "x2": 900, "pins": [{"x": 300}, {"x": 800}]}]
}
```

### 校验项

- 铺砌：块面积和 = 安全区面积、两两内部不相交、无越界、无被包围空隙（栅格连通性判定）
- 行表：信号网络唯一、行距为 `L0` 整数倍、行 x 范围覆盖全部引脚 x
- 电源/地：列在 `power_nets` 中的网络不得出现在行表里（它们逐点就近放锚点，不用导线汇流）

### 退出码

`0` 通过；`1` 存在问题项；`2` 输入错误或校验异常。

