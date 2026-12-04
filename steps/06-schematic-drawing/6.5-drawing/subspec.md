# 子步骤 6.5 原理图绘制

## 目标

按合并网表在 LC CLI 中完成符号确认、器件放置、参数封装设置与连线。

## 输入

### 参考信息

- `merged-netlist.csv`
- `connection-parts.md`、各模块 `type-spec.md`
- 步骤 04 `04-chip-summary.md`

### 约束信息

- 宪章 C-1 至 C-16
- 步骤 06 `rules.md`
- 图框保留与标题栏禁入区参数

> 本子步骤产出统一写入**本步骤产物目录**下的 `<工程工作路径>/steps/06-schematic-drawing/`（见宪章 C-7）。

## 产出

- `01-symbol-map.md`
- `02-placement.md`（实时更新）
- `03-connection-log.md`
- `04-netlist-compare.md`
- `05-layout-check.md`

## 验收标准

- A1 标准器件用嘉立创标准符号；非标准器件检索到合适型号并记录理由
- A2 就近平放置；放不下则分组并用网络标签连接，记录原因
- A3 参数按规格设置，封装默认 0603，人工指定优先并记录
- A4 连接严格按 `merged-netlist.csv`，NC 引脚不连
- A5 EDA 网表与 `merged-netlist.csv` 逐网络一致，差异已解释
- A6 无重叠、无越框、未进入标题栏禁入区、图框完整


