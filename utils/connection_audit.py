#!/usr/bin/env python3
"""器件连接方式审核：直连不得用网络标签；电源/地必须用符号。

用法：python connection_audit.py connections.json

输入：
{
  "power_nets": ["VBUS"],
  "ground_nets": ["GND"],
  "connections": [
    {"net": "PROG", "from": "U1:2", "to": "R1:2", "method": "wire", "adjacent": true},
    {"net": "VBUS", "from": "U1:4", "to": null, "method": "power_symbol"},
    {"net": "PWM",  "from": "U3:3", "to": "R4:1", "method": "label", "adjacent": false}
  ]
}

method 取值：wire（直连导线）/ label（网络标签）/ power_symbol / ground_symbol

判定：
- adjacent=true 的连接使用 label → 违规（应为 wire）
- 电源网络使用 label → 违规（应为 power_symbol）
- 地网络使用 label → 违规（应为 ground_symbol）
- 电源/地网络没有任何符号 → 违规

退出码：0 通过；1 存在问题；2 输入错误。
"""
import json
import sys

for _stream in (sys.stdout, sys.stderr):
    try:
        if getattr(_stream, "encoding", "").lower() not in ("utf-8", "utf8"):
            _stream.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

VALID = {"wire", "label", "power_symbol", "ground_symbol"}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    try:
        with open(sys.argv[1], "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("输入顶层必须是对象")
        conns = data.get("connections")
        if not isinstance(conns, list):
            raise ValueError("connections 必须是数组")
        power = set(data.get("power_nets") or [])
        ground = set(data.get("ground_nets") or [])
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("输入错误: %s" % exc, file=sys.stderr)
        return 2

    adjacent_with_label = []
    power_with_label = []
    ground_with_label = []
    bad_method = []
    power_symbols = {}
    ground_symbols = {}

    for c in conns:
        net = c.get("net")
        method = str(c.get("method", ""))
        if method not in VALID:
            bad_method.append({"net": net, "method": method})
            continue
        if c.get("adjacent") and method == "label":
            adjacent_with_label.append({"net": net, "from": c.get("from"), "to": c.get("to")})
        if net in power:
            if method == "label":
                power_with_label.append({"net": net, "from": c.get("from")})
            if method == "power_symbol":
                power_symbols[net] = power_symbols.get(net, 0) + 1
        if net in ground:
            if method == "label":
                ground_with_label.append({"net": net, "from": c.get("from")})
            if method == "ground_symbol":
                ground_symbols[net] = ground_symbols.get(net, 0) + 1

    missing_power_symbol = sorted(n for n in power if power_symbols.get(n, 0) == 0)
    missing_ground_symbol = sorted(n for n in ground if ground_symbols.get(n, 0) == 0)

    ok = not (adjacent_with_label or power_with_label or ground_with_label
              or bad_method or missing_power_symbol or missing_ground_symbol)
    result = {
        "ok": ok,
        "adjacent_with_label": adjacent_with_label,
        "power_with_label": power_with_label,
        "ground_with_label": ground_with_label,
        "bad_method": bad_method,
        "missing_power_symbol": missing_power_symbol,
        "missing_ground_symbol": missing_ground_symbol,
        "power_symbol_count": power_symbols,
        "ground_symbol_count": ground_symbols,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
