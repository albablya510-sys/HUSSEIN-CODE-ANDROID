#!/usr/bin/env python3
"""Read-only inventory of the existing HCL implementation; does not modify source."""
from pathlib import Path
import ast
import re
import sys

root = Path(sys.argv[1])
pyroot = root / "app/src/main/python"
targets = [
    pyroot / "hussein.py",
    pyroot / "hussein_vm.py",
    pyroot / "android_bridge.py",
]
lines = [
    "# HCL Core Source Audit",
    "",
    "This report is generated from the archived source. It inventories implementation; it does not assume features from UI labels.",
    "",
]
for path in targets:
    lines += [f"## {path.relative_to(root)}", ""]
    if not path.exists():
        lines += ["**MISSING**", ""]
        continue
    source = path.read_text(encoding="utf-8")
    lines += [f"- Lines: {len(source.splitlines())}", f"- Bytes: {len(source.encode('utf-8'))}"]
    try:
        tree = ast.parse(source)
        classes, funcs = [], []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                classes.append((node.name, node.lineno))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.append((node.name, node.lineno))
        lines += ["- Classes: " + (", ".join(f"`{n}` (L{ln})" for n, ln in sorted(classes, key=lambda x:x[1])) or "none")]
        lines += ["- Functions: " + (", ".join(f"`{n}` (L{ln})" for n, ln in sorted(funcs, key=lambda x:x[1])) or "none")]
    except SyntaxError as exc:
        lines += [f"- Python parse error: {exc}"]
    lines.append("")
    kws = sorted(set(re.findall(r"(?<![\\w])(?:اطبع|إذا|وإلا|كرر|طالما|دالة|ارجع|نهاية|print|if|else|while|for|def|return)(?![\\w])", source)))
    lines += ["- Language keyword-like strings found in this module: " + (", ".join(kws) or "none"), ""]

tests = sorted((root).rglob("test*.py")) + sorted((root).rglob("*_test.py"))
lines += ["## Test inventory", ""]
if tests:
    for p in tests:
        lines.append(f"- `{p.relative_to(root)}` ({len(p.read_text(encoding='utf-8', errors='replace').splitlines())} lines)")
else:
    lines.append("No test files found by filename pattern.")
lines += ["", "## Source files relevant to language/runtime", ""]
for p in sorted(root.rglob("*.py")):
    if any(part in {"build", ".gradle"} for part in p.parts):
        continue
    lines.append(f"- `{p.relative_to(root)}`")
lines += ["", "## Scope note", "", "This is an inventory only. Grammar, syntax, runtime semantics, and interpreter/VM parity must be established by reading the implementation and executing focused tests.", ""]
print("\\n".join(lines))
