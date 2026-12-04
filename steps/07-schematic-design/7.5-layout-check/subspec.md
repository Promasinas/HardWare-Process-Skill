# 子步骤 7.5 布局合理性校验

## 目标

先用 agent 初判、再用脚本精细化校验布局合理性，形成结构化判定依据。

## 输入

### 参考信息

- `02-placement.md`、`04-wiring-table.md`
- 图框尺寸与标题栏禁入区

### 约束信息

- 宪章 C-1 至 C-16、步骤 07 `rules.md`
- `utils/layout_check.py` 的输出语义

> 本子步骤产出统一写入**本步骤产物目录**下的 `<工程工作路径>/steps/07-schematic-design/`（见宪章 C-7）。

## 产出

- `05-layout-report.json`：脚本输出
- `02-placement.md` 中的初判记录章节

## 验收标准

- A1 agent 初判记录完整：就近率、分组数、交叉次数、标签密度
- A2 脚本已执行且 ok 为 true、unchecked 为空
- A3 无越框、无禁入区侵入、最小间距满足要求
- A4 结论以脚本为准，初判与脚本冲突时以脚本为准并说明
