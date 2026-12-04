# 子步骤 5.3 自建网表

## 目标

依据 5.1 的模块规则、5.2 的器件规格与步骤 02 的模块接口定义，**自行编写网表文件**表征器件间的连接方式。本步骤是模块内部设计走向模块间连接的起点。

## 输入

### 参考信息

- 步骤 02 `03-module-design.md`：模块接口表（跨模块连接的唯一依据）
- 步骤 04 `04-chip-summary.md`：引脚定义与引脚功能
- `modules/<模块名>/subrule.md`：本模块规则
- `modules/<模块名>/type-spec.md`：周围器件位号、数量与所属主要器件
- `search-index.md` 登记的整理文件

### 约束信息

- 宪章 C-1 至 C-16：流程与记录约束
- 步骤 05 `rules.md`：本步骤全部硬性规则
- `modules/<模块名>/subrule.md`：模块级硬性约束
- 步骤 02 接口表：总线类型、方向、电压域约束

## 产出

- `netlist/01-connection-thinking.md`
- `netlist/02-search-log.md`
- `netlist/netlist.csv`
- `netlist/netlist-spec.md`
- `netlist/netlist-check.md`

## 验收标准

- A1 网表为自行编写，未直接使用嘉立创自动生成的网表作为交付物
- A2 覆盖全部器件与全部引脚，无遗漏
- A3 未连接引脚均以 `type=NC` 显式列出
- A4 每个非全局网络至少两个节点
- A5 网络命名符合 `netlist-spec.md`，无同义异名
- A6 位号与引脚均可在器件清单与芯片文档中找到
- A7 跨模块网络在 `note` 中标注两端模块
- A8 每条连接可追溯到环节 1 或 2 的依据
- A9 `netlist-check.md` 记录校验项、问题与修正



