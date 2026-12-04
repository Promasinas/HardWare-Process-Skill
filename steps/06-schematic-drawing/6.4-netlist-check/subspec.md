# 子步骤 6.4 网表自检

## 目标

对合并后的网表做完整性与有效性自检，作为绘制前的最后一道网表关卡。

## 输入

### 参考信息

- `merged-netlist.csv`、`netlist-merge-log.md`、`netlist-diff.md`
- 步骤 04 `04-chip-summary.md` 引脚定义

### 约束信息

- 宪章 C-1 至 C-16
- 步骤 06 `rules.md`
- 步骤 05 `5.3-netlist/NETLIST-FORMAT.md`

> 本子步骤产出统一写入**本步骤产物目录**下的 `<工程工作路径>/steps/06-schematic-drawing/`（见宪章 C-7）。

## 产出

- `netlist-check.md`

## 验收标准

- A1 校验引脚覆盖：每个器件每个引脚都在网表或 NC 中
- A2 校验网络有效性：非全局网络至少两节点
- A3 校验命名一致性、位号有效性、引脚有效性
- A4 校验连接器件是否都在网表中
- A5 校验跨模块网络是否都有接口表依据
- A6 问题与修正均记录

