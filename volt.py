#!/usr/bin/env python3
"""A tiny, readable VOLT language interpreter.

Supported statements:
    let name = expression
    say expression
    edit "filename.txt"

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
        output: list[str] = []
        for line_number, raw_line in enumerate(source.splitlines(), 1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                if line.startswith("let "):
                    name, expression = self._assignment(line[4:])
                    self.variables[name] = self._expression(expression)
                elif line.startswith("say "):
                    output.append(str(self._expression(line[4:])))
                elif line.startswith("edit "):
                    filename = self._expression(line[5:])
                    if not isinstance(filename, str):
                        raise VoltError("edit needs a filename string")
                    launch_editor(Path(filename))
                    output.append(f"Edited {filename}")
                else:
                    raise VoltError("expected 'let', 'say', or 'edit'")
            except (VoltError, ValueError, SyntaxError, ZeroDivisionError) as error:
                raise VoltError(f"line {line_number}: {error}") from error
        return output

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
        raise VoltError("unsupported expression")


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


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
