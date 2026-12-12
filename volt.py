#!/usr/bin/env python3
"""A tiny, readable VOLT language interpreter.

Supported statements:
    let name = expression
    say expression
    edit "filename.txt"
    if expression ... end
    repeat number ... end

Expressions support numbers, strings, variables, and + - * / operators.
This is intentionally a teaching language, not a production runtime.
"""

from __future__ import annotations

import ast
import operator
import sys
from pathlib import Path


class VoltError(Exception):
    """A friendly language error with a source line number."""


class Interpreter:
    def __init__(self) -> None:
        self.variables: dict[str, object] = {}

    def run(self, source: str) -> list[str]:
        lines = [
            (line_number, raw_line.strip())
            for line_number, raw_line in enumerate(source.splitlines(), 1)
            if raw_line.strip() and not raw_line.strip().startswith("#")
        ]
        statements, next_index = self._parse_block(lines, 0)
        if next_index != len(lines):
            raise VoltError(f"line {lines[next_index][0]}: unexpected 'end'")
        return self._execute(statements)

    def _parse_block(self, lines, index: int, nested: bool = False):
        statements = []
        while index < len(lines):
            line_number, line = lines[index]
            if line == "end":
                if not nested:
                    return statements, index
                return statements, index + 1
            if line.startswith("if "):
                body, index = self._parse_block(lines, index + 1, True)
                statements.append((line_number, "if", line[3:].strip(), body))
                continue
            if line.startswith("repeat "):
                body, index = self._parse_block(lines, index + 1, True)
                statements.append((line_number, "repeat", line[7:].strip(), body))
                continue
            statements.append((line_number, "simple", line))
            index += 1
        if nested:
            raise VoltError(f"line {lines[-1][0]}: block needs 'end'")
        return statements, index

    def _execute(self, statements) -> list[str]:
        output: list[str] = []
        for line_number, kind, *parts in statements:
            try:
                if kind == "if":
                    condition, body = parts
                    if self._expression(condition):
                        output.extend(self._execute(body))
                elif kind == "repeat":
                    count = self._expression(parts[0])
                    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                        raise VoltError("repeat needs a non-negative integer")
                    for _ in range(count):
                        output.extend(self._execute(parts[1]))
                else:
                    output.extend(self._execute_simple(parts[0]))
            except (VoltError, ValueError, SyntaxError, ZeroDivisionError) as error:
                raise VoltError(f"line {line_number}: {error}") from error
        return output

    def _execute_simple(self, line: str) -> list[str]:
        if line.startswith("let "):
            name, expression = self._assignment(line[4:])
            self.variables[name] = self._expression(expression)
            return []
        if line.startswith("say "):
            return [str(self._expression(line[4:]))]
        if line.startswith("edit "):
            filename = self._expression(line[5:])
            if not isinstance(filename, str):
                raise VoltError("edit needs a filename string")
            launch_editor(Path(filename))
            return [f"Edited {filename}"]
        raise VoltError("expected 'let', 'say', 'edit', 'if', 'repeat', or 'end'")

    @staticmethod
    def _assignment(text: str) -> tuple[str, str]:
        if "=" not in text:
            raise VoltError("assignment needs '='")
        name, expression = (part.strip() for part in text.split("=", 1))
        if not name.isidentifier():
            raise VoltError(f"invalid variable name: {name!r}")
        if not expression:
            raise VoltError("assignment needs a value")
        return name, expression

    def _expression(self, text: str) -> object:
        tree = ast.parse(text, mode="eval")
        return self._eval(tree.body)

    def _eval(self, node: ast.AST) -> object:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, str)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in self.variables:
                raise VoltError(f"unknown variable: {node.id}")
            return self.variables[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left = self._eval(node.left)
            right = self._eval(node.right)
            return OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
            return UNARY_OPERATORS[type(node.op)](self._eval(node.operand))
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left = self._eval(node.left)
            right = self._eval(node.comparators[0])
            comparison = COMPARISONS.get(type(node.ops[0]))
            if comparison is None:
                raise VoltError("unsupported comparison")
            return comparison(left, right)
        raise VoltError("unsupported expression")


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
COMPARISONS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


def launch_editor(path: Path) -> None:
    """Open a tiny desktop editor for one explicitly requested file."""
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError as error:
        raise VoltError("the desktop editor needs Python Tk support") from error

    root = tk.Tk()
    root.title(f"VOLT Editor — {path}")
    root.geometry("760x520")
    text = tk.Text(root, wrap="word", undo=True, font=("monospace", 12))
    text.pack(fill="both", expand=True, padx=10, pady=(10, 4))
    if path.exists():
        text.insert("1.0", path.read_text(encoding="utf-8"))

    def save() -> None:
        path.write_text(text.get("1.0", "end-1c"), encoding="utf-8")
        messagebox.showinfo("VOLT Editor", f"Saved {path}")

    buttons = tk.Frame(root)
    buttons.pack(fill="x", padx=10, pady=(4, 10))
    tk.Button(buttons, text="Save", command=save, width=10).pack(side="left")
    tk.Button(buttons, text="Close", command=root.destroy, width=10).pack(side="right")
    root.mainloop()


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python volt.py examples/hello.volt", file=sys.stderr)
        return 2
    source = Path(argv[1]).read_text(encoding="utf-8")
    try:
        for line in Interpreter().run(source):
            print(line)
    except VoltError as error:
        print(f"VOLT error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
