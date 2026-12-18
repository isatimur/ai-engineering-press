const fs = require("fs");
const path = require("path");

const [typescriptPath, ...files] = process.argv.slice(2);
const ts = require(path.resolve(typescriptPath));

function scriptKindFor(file) {
  if (file.endsWith(".tsx")) return ts.ScriptKind.TSX;
  if (file.endsWith(".ts")) return ts.ScriptKind.TS;
  if (file.endsWith(".jsx")) return ts.ScriptKind.JSX;
  return ts.ScriptKind.JS;
}

function commentsIn(file) {
  const text = fs.readFileSync(file, "utf8");
  const source = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, scriptKindFor(file));
  const seen = new Map();
  const jsxTextSpans = [];
  const insideJsxText = (pos) => jsxTextSpans.some(([start, end]) => pos >= start && pos < end);
  const collect = (ranges) => {
    for (const range of ranges || []) {
      if (!seen.has(range.pos)) seen.set(range.pos, text.slice(range.pos, range.end));
    }
  };
  const findJsxText = (node) => {
    if (node.kind === ts.SyntaxKind.JsxText) jsxTextSpans.push([node.pos, node.end]);
    node.forEachChild(findJsxText);
  };
  findJsxText(source);
  const visit = (node) => {
    collect(ts.getLeadingCommentRanges(text, node.pos));
    collect(ts.getTrailingCommentRanges(text, node.end));
    if (node.kind === ts.SyntaxKind.JsxExpression && !node.expression) {
      collect(ts.getLeadingCommentRanges(text, node.getStart(source) + 1));
    }
    for (const child of node.getChildren(source)) visit(child);
  };
  visit(source);
  return [...seen.entries()].filter(([pos]) => !insideJsxText(pos)).map(([pos, body]) => ({
    line: source.getLineAndCharacterOfPosition(pos).line + 1,
    text: body,
  }));
}

const report = files.map((file) => ({ file, comments: commentsIn(file) }));
process.stdout.write(JSON.stringify(report));
