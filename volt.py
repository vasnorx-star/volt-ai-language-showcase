#!/usr/bin/env python3
"""A tiny, readable VOLT language interpreter.

Supported statements:
    let name = expression
    say expression
    edit "filename.txt"
    if expression ... end
    repeat number ... end
    fn name(args) ... end
    return expression

Expressions support numbers, strings, booleans, lists, variables, comparisons,
logical operators, and + - * / operators.
This is intentionally a teaching language, not a production runtime.
"""

from __future__ import annotations

import ast
import operator
import sys
from pathlib import Path


class VoltError(Exception):
    """A friendly language error with a source line number."""


class ReturnSignal(Exception):
    def __init__(self, value: object):
        self.value = value


class Interpreter:
    def __init__(self) -> None:
        self.variables: dict[str, object] = {}
        self.functions: dict[str, tuple[list[str], list[tuple]]] = {}

    def run(self, source: str) -> list[str]:
        lines = [
            (line_number, raw_line.strip())
            for line_number, raw_line in enumerate(source.splitlines(), 1)
            if raw_line.strip() and not raw_line.strip().startswith("#")
        ]
        statements, next_index, marker = self._parse_block(lines, 0)
        if marker:
            raise VoltError(f"line {lines[next_index - 1][0]}: unexpected 'else'")
        if next_index != len(lines):
            raise VoltError(f"line {lines[next_index][0]}: unexpected 'end'")
        try:
            return self._execute(statements)
        except ReturnSignal as error:
            raise VoltError("return can only be used inside a function") from error

    def _parse_block(self, lines, index: int, nested: bool = False):
        statements = []
        while index < len(lines):
            line_number, line = lines[index]
            if line in {"end", "else"}:
                if not nested:
                    return statements, index, line == "else"
                return statements, index + 1, line == "else"
            if line.startswith("if "):
                body, index, has_else = self._parse_block(lines, index + 1, True)
                alternate = []
                if has_else:
                    alternate, index, extra_else = self._parse_block(lines, index, True)
                    if extra_else:
                        raise VoltError(f"line {lines[index - 1][0]}: unexpected 'else'")
                statements.append((line_number, "if", line[3:].strip(), body, alternate))
                continue
            if line.startswith("repeat "):
                body, index, has_else = self._parse_block(lines, index + 1, True)
                if has_else:
                    raise VoltError(f"line {lines[index - 1][0]}: 'else' only works with 'if'")
                statements.append((line_number, "repeat", line[7:].strip(), body))
                continue
            if line.startswith("fn "):
                name, parameters = self._function_header(line[3:])
                body, index, has_else = self._parse_block(lines, index + 1, True)
                if has_else:
                    raise VoltError(f"line {lines[index - 1][0]}: functions cannot have 'else'")
                statements.append((line_number, "fn", name, parameters, body))
                continue
            statements.append((line_number, "simple", line))
            index += 1
        if nested:
            raise VoltError(f"line {lines[-1][0]}: block needs 'end'")
        return statements, index, False

    def _execute(self, statements) -> list[str]:
        output: list[str] = []
        for line_number, kind, *parts in statements:
            try:
                if kind == "if":
                    condition, body, alternate = parts
                    if self._expression(condition):
                        output.extend(self._execute(body))
                    else:
                        output.extend(self._execute(alternate))
                elif kind == "repeat":
                    count = self._expression(parts[0])
                    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                        raise VoltError("repeat needs a non-negative integer")
                    for _ in range(count):
                        output.extend(self._execute(parts[1]))
                elif kind == "fn":
                    self.functions[parts[0]] = (parts[1], parts[2])
                else:
                    output.extend(self._execute_simple(parts[0]))
            except ReturnSignal:
                raise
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
        if line.startswith("return "):
            raise ReturnSignal(self._expression(line[7:]))
        raise VoltError("expected 'let', 'say', 'edit', 'if', 'repeat', 'fn', or 'end'")

    @staticmethod
    def _function_header(text: str) -> tuple[str, list[str]]:
        if not text.endswith(")") or "(" not in text:
            raise VoltError("function needs a name and parentheses")
        name, raw_parameters = text[:-1].split("(", 1)
        name = name.strip()
        parameters = [item.strip() for item in raw_parameters.split(",") if item.strip()]
        if not name.isidentifier() or any(not item.isidentifier() for item in parameters):
            raise VoltError("invalid function name or parameter")
        if len(parameters) != len(set(parameters)):
            raise VoltError("function parameters must be unique")
        return name, parameters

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
        if isinstance(node, ast.Constant) and isinstance(node.value, (bool, int, float, str)):
            return node.value
        if isinstance(node, ast.List):
            return [self._eval(item) for item in node.elts]
        if isinstance(node, ast.Name):
            if node.id == "true":
                return True
            if node.id == "false":
                return False
            if node.id not in self.variables:
                raise VoltError(f"unknown variable: {node.id}")
            return self.variables[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left = self._eval(node.left)
            right = self._eval(node.right)
            return OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
            return UNARY_OPERATORS[type(node.op)](self._eval(node.operand))
        if isinstance(node, ast.BoolOp) and type(node.op) in BOOL_OPERATORS:
            values = [self._eval(value) for value in node.values]
            return BOOL_OPERATORS[type(node.op)](values)
        if isinstance(node, ast.Compare):
            values = [self._eval(node.left)] + [self._eval(item) for item in node.comparators]
            for left, right, comparison_node in zip(values, values[1:], node.ops):
                comparison = COMPARISONS.get(type(comparison_node))
                if comparison is None or not comparison(left, right):
                    return False
            return True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in self.functions:
                raise VoltError(f"unknown function: {node.func.id}")
            parameters, body = self.functions[node.func.id]
            if len(parameters) != len(node.args):
                raise VoltError(f"function {node.func.id} expects {len(parameters)} arguments")
            arguments = [self._eval(argument) for argument in node.args]
            saved_variables = self.variables
            self.variables = dict(saved_variables)
            self.variables.update(zip(parameters, arguments))
            try:
                self._execute(body)
            except ReturnSignal as returned:
                return returned.value
            finally:
                self.variables = saved_variables
            return None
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
BOOL_OPERATORS = {
    ast.And: lambda values: all(values),
    ast.Or: lambda values: any(values),
}


def launch_editor(path: Path) -> None:
    """Open a tiny desktop editor for one explicitly requested file."""
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError as error:
        raise VoltError("the desktop editor needs Python Tk support") from error

    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise VoltError("the desktop editor needs a graphical desktop session") from error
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
