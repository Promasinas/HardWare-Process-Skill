#!/usr/bin/env python3
"""文档一致性审计：目标章节 / 编号连续性 / 结构声明 / 陈旧引用。

用法：
    python doc_audit.py [--root <skill 根目录>] [--json]

检查项：
1. 每个 .md 必须包含 `## 目标`；
2. rules.md 的 M/S 编号必须从 1 连续；spec.md/subspec.md 的 P/E/V/A 同理；
3. spec.md 结构块中声明的子步骤目录必须真实存在，实际目录也必须在结构块中声明；
4. 不得残留旧路径引用（可配置）。

退出码：0 通过；1 存在问题；2 参数错误。
"""
import argparse
import json
import re
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        if getattr(_stream, "encoding", "").lower() not in ("utf-8", "utf8"):
            _stream.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

STALE = ["7.4-wiring", "7.5-layout-check", "6.5-drawing", "6.6-final-check", "artifacts/"]
RULE_ID = re.compile(r"^- (M|S)(\d+) ")
ITEM_ID = re.compile(r"^- (P|E|V|A)(\d+) ")
STRUCT = re.compile(r"^\+-- (\d+\.\d+-[a-z0-9-]+)/")


def continuous(numbers):
    return numbers == list(range(1, len(numbers) + 1))


def audit(root: Path):
    issues = []
    md_files = sorted(root.rglob("*.md"))
    for path in md_files:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if "## 目标" not in text:
            issues.append({"type": "missing_goal", "file": rel})
        for stale in STALE:
            if stale in text:
                issues.append({"type": "stale_reference", "file": rel, "ref": stale})
        if path.name == "rules.md":
            for prefix in ("M", "S"):
                nums = [int(m.group(2)) for m in (RULE_ID.match(l) for l in text.splitlines()) if m and m.group(1) == prefix]
                if nums and not continuous(nums):
                    issues.append({"type": "numbering_gap", "file": rel, "prefix": prefix, "found": nums})
        if path.name in ("spec.md", "subspec.md"):
            for prefix in ("P", "E", "V", "A"):
                nums = [int(m.group(2)) for m in (ITEM_ID.match(l) for l in text.splitlines()) if m and m.group(1) == prefix]
                if nums and not continuous(nums):
                    issues.append({"type": "numbering_gap", "file": rel, "prefix": prefix, "found": nums})
            declared = []
            for line in text.splitlines():
                m = STRUCT.match(line)
                if m:
                    declared.append(m.group(1))
            if declared:
                step_dir = path.parent
                actual = {p.name for p in step_dir.iterdir() if p.is_dir()}
                for miss in sorted(set(declared) - actual):
                    issues.append({"type": "declared_missing", "file": rel, "dir": miss})
                for extra in sorted(actual - set(declared) - {"units"}):
                    issues.append({"type": "undeclared_dir", "file": rel, "dir": extra})
    return {"ok": not issues, "root": str(root), "md_files": len(md_files), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description="skill 文档一致性审计")
    parser.add_argument("--root", default=None, help="skill 根目录，默认为本脚本上级目录")
    parser.add_argument("--json", action="store_true", help="仅输出 JSON")
    try:
        args = parser.parse_args()
    except SystemExit:
        return 2
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    if not root.is_dir():
        print("输入错误: 根目录不存在: %s" % root, file=sys.stderr)
        return 2
    result = audit(root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("扫描 %d 个 Markdown 文件" % result["md_files"])
        if result["ok"]:
            print("通过：目标章节 / 编号连续 / 结构一致 / 无陈旧引用")
        else:
            for issue in result["issues"]:
                print("问题: %s" % json.dumps(issue, ensure_ascii=False))
        print(json.dumps(result, ensure_ascii=False, indent=2) if result["ok"] else "")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
