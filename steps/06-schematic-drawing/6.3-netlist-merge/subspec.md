# 子步骤 6.3 网表增量合并

## 目标

以步骤 05 的模块网表为基线，增量补全跨模块连接与连接器件，形成全项目网表。

## 输入

### 参考信息

- 步骤 05 各模块 `netlist.csv`、`cross-module-pending.md`
- 6.2 `connection-parts.md`
- 步骤 02 模块接口表

### 约束信息

- 宪章 C-1 至 C-16
- 步骤 06 `rules.md`
- `netlist/netlist-spec.md` 命名与字段规范

## 产出

- `merged-netlist.csv`
- `netlist-merge-log.md`：逐条变更记录
- `netlist-diff.md`：相对步骤 05 的差异

## 验收标准

- A1 以步骤 05 网表为基线增量修改，未重写、未丢失原有连接
- A2 跨模块连接全部补全，两端位号与引脚明确
- A3 6.2 的连接器件全部进入网表
- A4 网络命名符合规范，冲突已统一并记录
- A5 每条变更都有记录与依据
- A6 接口表信息不足时已返工，未凭推测补全
