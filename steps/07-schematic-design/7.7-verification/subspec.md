# 子步骤 7.7 网表比对与几何校验

## 目标

用脚本一次性判定四类几何约束与网表等价性，形成可复核的校验报告。

## 输入

### 参考信息

- `02-bisection.json`、`04-rows.json`
- `03-placement.md`、`06-net-naming.md`
- EDA 网表 `sch_Netlist.getNetlist`
- `merged-netlist.csv`

### 约束信息

- 四项几何校验全部通过才可进入 7.8

## 执行

1. 铺砌校验：`utils/tiling_check.py --mode tiling`
2. 行距校验：`utils/tiling_check.py --mode rows`
3. 覆盖校验：行 x 范围 vs 引脚 x 范围、器件坐标 vs 画布读数
4. 命名校验：格式、唯一性、长度、字符集
5. 网表比对：逐网络比对网络名集合、连接数、引脚集合
6. 汇总为 `07-netlist-compare.md`，任一项失败即判返工

## 产出

- `07-netlist-compare.md`：四项几何校验结果 + 网表比对表

## 验收标准

- A1 四项几何校验均有 ok 字段与问题列表
- A2 网表网络数、连接数、引脚集合与合并网表一致
- A3 每个网络的名称与映射表一致
- A4 无 NC 引脚被连接
- A5 结论只能是通过或返工