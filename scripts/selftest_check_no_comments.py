#!/usr/bin/env python3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_no_comments as checker

failures = []


def expect(label, findings, count):
    if len(findings) != count:
        failures.append(f"{label}: expected {count} findings, got {findings}")


expect("python hash comment", checker.python_findings("x = 1  # why\n"), 1)
expect("python function docstring",
       checker.python_findings('def f():\n    """Explain."""\n    return 1\n'), 1)
expect("python printed module docstring",
       checker.python_findings('"""usage: tool"""\nprint(__doc__)\n'), 0)
expect("python noqa directive", checker.python_findings("import os  # noqa: F401\n"), 0)
expect("python hash inside string", checker.python_findings("x = '# not a comment'\n"), 0)

expect("yaml full-line comment", checker.hash_findings("  # explain\nrun: echo hi\n"), 1)
expect("yaml trailing comment", checker.hash_findings("run: echo hi # explain\n"), 1)
expect("shebang", checker.hash_findings("#!/usr/bin/env bash\necho hi\n"), 0)
expect("markdown heading in a body", checker.hash_findings("  ## Review checklist\n"), 0)
expect("hash inside quotes", checker.hash_findings("run: echo 'a # b'\n"), 0)

expect("css comment", checker.css_findings("a { color: red; } /* why */\n"), 1)

script_cases = {
    "line.ts": ("const a = 1; // why\n", 1),
    "block.tsx": ("export const A = () => <div>{/* why */}</div>;\n", 1),
    "jsxtext.tsx": ("export const B = () => <span>CH. 1 //{' '}<b>x</b></span>;\n", 0),
    "template.ts": ("const url = `https://${host}//path`;\n", 0),
    "string.js": ("const s = 'see https://example.com';\n", 0),
    "regex.mjs": ("const r = /a\\/\\/b/;\n", 0),
    "directive.ts": ("// @ts-expect-error\nconst x: number = 'a';\n", 0),
    "reference.d.ts": ('/// <reference types="vite/client" />\n', 0),
}
with tempfile.TemporaryDirectory() as folder:
    paths = {}
    for name, (source, _) in script_cases.items():
        path = Path(folder) / name
        path.write_text(source, encoding="utf-8")
        paths[str(path)] = name
    results = checker.script_findings(list(paths))
    for path, name in paths.items():
        expect(f"script {name}", results[path], script_cases[name][1])

for failure in failures:
    print("FAIL", failure)
print(f"{len(failures)} failures")
sys.exit(1 if failures else 0)
