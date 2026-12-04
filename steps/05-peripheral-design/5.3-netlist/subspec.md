# 子步骤 5.3 自建网表

## 目的

依据 5.1 的模块规则、5.2 的器件规格与步骤 02 的模块接口定义，**自行编写网表文件**表征器件间的连接方式。本步骤是模块内部设计走向模块间连接的起点。

## 输入

- `modules/<模块名>/subrule.md`、`type-spec.md`
- 步骤 02 `03-module-design.md`（模块接口定义）
- 步骤 04 `04-chip-summary.md`（引脚定义）
- `search-index.md` 登记的整理文件

## 网表格式（自定义）

主文件 `netlist.csv`，表头：

```
net,designator,pin,pinName,module,type,note
```

| 列 | 含义 |
| --- | --- |
| net | 网络名，按 `netlist-spec.md` 命名规范 |
| designator | 器件位号 |
| pin | 引脚号 |
| pinName | 引脚名称（与芯片文档一致） |
| module | 所属模块 |
| type | POWER / SIGNAL / NC |
| note | 备注（跨模块连接标注两端模块） |

## 内部执行顺序（不得跳序）

### 环节 1 连接建模

- 依据模块接口定义与芯片引脚功能，列出连接关系草案；
- 标注每条连接的来源；
- 产出 `netlist/01-connection-thinking.md`。

### 环节 2 检索与引用

- 从 `04-chip-summary.md`、`03-module-design.md`、`type-spec.md` 检索引脚与接口信息；
- 只读命中片段，不整份通读；
- 记录到 `netlist/02-search-log.md`。

### 环节 3 编写网表

- 按格式编写 `netlist/netlist.csv`；
- 每个器件引脚占一行，未连接引脚以 `type=NC` 显式列出；
- 跨模块网络在 `note` 中标注两端模块；
- 同步编写 `netlist/netlist-spec.md`（命名规范、类型定义、字段约束）。

### 环节 4 网表自校验

- 校验：引脚覆盖完整性、网络有效性（非全局网络至少两节点）、命名一致性、位号有效性、引脚有效性；
- 结果写入 `netlist/netlist-check.md`，列出问题与修正。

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
