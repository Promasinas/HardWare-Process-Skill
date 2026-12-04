# 子步骤 7.5 连线绘制

## 目标

按合并网表逐网络连线，并用表格实时完整表征每根导线。

## 输入

### 参考信息

- 步骤 06 `merged-netlist.csv`
- `02-placement.md`：器件位置与包围盒
- `sch_SourcePin.getGeometry`：引脚绝对坐标

### 约束信息

- 宪章 C-1 至 C-16、步骤 07 `rules.md`
- 导线端点容差 0.25 单位

> 本子步骤产出统一写入**本步骤产物目录**下的 `<工程工作路径>/steps/07-schematic-design/`（见宪章 C-7）。

## 产出

- `04-wiring-table.md`：net / from_ref / from_pin / from_xy / to_ref / to_pin / to_xy / waypoints / style（实时更新）

## 验收标准

- A1 每个网络都已连线完成，无遗漏
- A2 连线表每行含起始元件、引脚、坐标、目标元件、引脚、坐标、途经点、样式
- A3 途经点足以还原走线（含全部拐点）
- A4 表格随每根导线完成即时更新
- A5 NC 引脚未连
- A6 导线端点精确落在引脚坐标上

