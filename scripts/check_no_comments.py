#!/usr/bin/env python3
import ast
import io
import json
import os
import re
import subprocess
import sys
import tokenize
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXEMPT_PREFIXES = ("99_Meta/vendor/", "website/public/experience/assets/")
TOOL_DIRECTIVE = re.compile(
    r"^#!|coding[:=]|noqa|type:\s*ignore|pragma|eslint-|@ts-|prettier-ignore|"
    r"istanbul|c8 ignore|shellcheck|biome-ignore|@vite-ignore|webpackChunkName|"
    r"SPDX-License|@refresh|@jsx|^/// <reference")
HASH_LINE = re.compile(r"^\s*#(\s|$)")
TRAILING_HASH = re.compile(r"\s#\s")
QUOTED_HASH = re.compile(r"(['\"]).*\s#\s.*\1")
CSS_COMMENT = re.compile(r"/\*.*?\*/", re.S)
TS_SUFFIXES = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
DEFAULT_TYPESCRIPT = REPO / "website" / "node_modules" / "typescript"


def tracked_files():
    listed = subprocess.run(["git", "-C", str(REPO), "ls-files"],
                            capture_output=True, text=True, check=True).stdout
    return [p for p in listed.splitlines()
            if "node_modules/" not in p and not p.startswith(EXEMPT_PREFIXES)]


def docstring_nodes(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            first = node.body[0] if node.body else None
            if (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
                    and isinstance(first.value.value, str)):
                yield node, first


def python_findings(text):
    findings = []
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.COMMENT and not TOOL_DIRECTIVE.search(token.string):
            findings.append((token.start[0], token.string))
    module_doc_is_printed = "__doc__" in text
    for owner, docstring in docstring_nodes(ast.parse(text)):
        if isinstance(owner, ast.Module) and module_doc_is_printed:
            continue
        findings.append((docstring.lineno, "docstring"))
    return findings


def hash_findings(text):
    findings = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if TOOL_DIRECTIVE.search(stripped):
            continue
        if HASH_LINE.match(line):
            findings.append((number, stripped))
        elif TRAILING_HASH.search(line) and not QUOTED_HASH.search(line):
            findings.append((number, stripped))
    return findings


def css_findings(text):
    return [(text.count("\n", 0, match.start()) + 1, match.group(0))
            for match in CSS_COMMENT.finditer(text)]


def script_findings(paths):
    if not paths:
        return {}
    typescript = Path(os.environ.get("TYPESCRIPT_PATH", DEFAULT_TYPESCRIPT))
    if not (typescript / "package.json").exists():
        sys.exit(f"typescript not found at {typescript}; run npm ci in website/ "
                 "or set TYPESCRIPT_PATH")
    scanner = REPO / "scripts" / "find_ts_comments.cjs"
    result = subprocess.run(["node", str(scanner), str(typescript), *paths],
                            capture_output=True, text=True, cwd=REPO)
    if result.returncode:
        sys.exit(f"find_ts_comments.cjs failed:\n{result.stderr[-2000:]}")
    return {entry["file"]: [(c["line"], c["text"]) for c in entry["comments"]
                            if not TOOL_DIRECTIVE.search(c["text"])]
            for entry in json.loads(result.stdout)}


def main(argv):
    candidates = argv or tracked_files()
    findings = {}
    scripts = []
    for path in candidates:
        if path.endswith(TS_SUFFIXES):
            scripts.append(path)
            continue
        if path.endswith(".py"):
            reader = python_findings
        elif path.endswith((".sh", ".yml", ".yaml")):
            reader = hash_findings
        elif path.endswith(".css"):
            reader = css_findings
        else:
            continue
        findings[path] = reader((REPO / path).read_text(encoding="utf-8"))
    findings.update(script_findings(scripts))
    total = 0
    for path in sorted(findings):
        for line, text in findings[path]:
            total += 1
            print(f"{path}:{line}: {text.splitlines()[0][:100]}")
    print(f"checked {len(findings)} files; comments found: {total}")
    if not findings:
        print("no source files were checked; refusing to pass", file=sys.stderr)
        return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
