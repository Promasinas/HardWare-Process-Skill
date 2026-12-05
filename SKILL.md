---
name: easyeda-hardware-design
description: 使用 LC CLI 按可追踪的阶段流程完成嘉立创 EDA 原理图设计，从技术调研、模块划分和器件选型推进到网表与原理图校验。适用于需要完整硬件设计流程与验收记录的任务；不覆盖 PCB 布局布线、固件、结构设计或生产认证。
---

# EasyEDA Hardware Design

按编号阶段推进硬件原理图设计，并把每一步的输入、产物、证据与检查结论留在工程目录中。

## 开始前

1. 读取 [constitution.md](constitution.md)，确认流程约束、产物位置和返工规则。
2. 将本 skill 目录视为只读规范；所有设计产物写入目标工程的 `steps/NN-<step>/`，流程日志写入 `log/worklog.md`。
3. 从目标工程现有状态确定当前步骤。没有有效检查记录时从步骤 00 开始；不得凭对话记忆认定前序步骤已通过。
4. LC CLI 的安装、连接、命令和 API 以 `easyeda-cli` skill（如已安装）及客户端实际结构化输出为准。依赖缺失或连接不满足步骤 00 时，报告阻塞，不得跳过。

## 目标

作为技能入口，告诉 agent 如何读取宪章、按步骤路由执行，并只用结构化证据判定结论。

## 执行当前步骤

- 只读取当前步骤的 `spec.md`、`rules.md`，以及其中明确指向的相关子步骤文件和上游产物；不要一次加载所有步骤。
- 严格执行「前置检查 → 执行 → 检查」。执行中的脚本或自检只生成证据，不替代步骤级检查结论。
- 检查结论只能是「通过」或「返工」。返工须定位根因步骤，并按宪章从根因步骤重新推进。
- 结论使用网表、坐标、包围盒、接口返回值和脚本报告等结构化证据；截图只用于人工参考。
- 仅在用户要求时插入人工审核，并按宪章记录结果。

## 步骤路由

| 步骤 | 规范入口 | 目的 |
| --- | --- | --- |
| 00 | [steps/00-env-ready/spec.md](steps/00-env-ready/spec.md) | 验证 LC CLI、连接与能力边界 |
| 01 | [steps/01-tech-research/spec.md](steps/01-tech-research/spec.md) | 整理资料并形成技术方案 |
| 02 | [steps/02-module-design/spec.md](steps/02-module-design/spec.md) | 划分模块、接口和候选拓扑 |
| 03 | [steps/03-key-part-selection/spec.md](steps/03-key-part-selection/spec.md) | 按模块选择重要器件 |
| 04 | [steps/04-chip-docs/spec.md](steps/04-chip-docs/spec.md) | 收集并提炼主要芯片文档 |
| 05 | [steps/05-peripheral-design/spec.md](steps/05-peripheral-design/spec.md) | 定义周围器件规格和模块内网表 |
| 06 | [steps/06-netlist-merge/spec.md](steps/06-netlist-merge/spec.md) | 补全模块间连接并合并网表 |
| 07 | [steps/07-schematic-design/spec.md](steps/07-schematic-design/spec.md) | 二分铺砌、纵向器件、横向导线行、电源上地下、统一命名与校验 |

几何校验工具的输入输出与退出码见 [utils/README.md](utils/README.md)。