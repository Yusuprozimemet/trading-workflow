"""Reads a strategy file. The check is a guard, not a sandbox: it looks at the text and refuses a file before it runs."""

import ast
import pathlib
from collections.abc import Callable
from typing import NamedTuple

ALLOWED = ("numpy", "math")
BANNED = ("open", "eval", "exec", "compile", "__import__", "globals", "getattr")


class Strategy(NamedTuple):
    name: str
    settings: dict
    indicators: Callable
    buy: Callable
    sell: Callable
    chart: list


def load(path):
    name = str(path)
    text = pathlib.Path(path).read_text(encoding="utf8")
    try:
        tree = ast.parse(text, filename=name)
    except SyntaxError as err:
        raise ValueError(f"{name} does not parse: line {err.lineno}") from None
    faults = _faults(tree)
    if faults:
        raise ValueError(f"{name} {min(faults)[3]}")
    missing = list(_missing(tree))
    if missing:
        raise ValueError(f"{name} has no {missing[0]}")
    # the file runs only now, after every check above has passed
    namespace = {"__name__": "strategy"}
    exec(compile(tree, name, "exec"), namespace)  # noqa: S102 (the checks above are the guard)
    chart = list(namespace.get("CHART", []))
    return Strategy(
        name,
        namespace["SETTINGS"],
        namespace["indicators"],
        namespace["buy"],
        namespace["sell"],
        chart,
    )


def _faults(tree):
    # each fault is (line, kind, column, message); an import (kind 0) sorts before a name
    # on the same line, so the first fault in the file is the smallest
    faults = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top not in ALLOWED:
                    faults.append((node.lineno, 0, node.col_offset, _imports(top)))
        elif isinstance(node, ast.ImportFrom):
            top = (node.module or "").split(".")[0]
            if node.level > 0:
                top = "." * node.level + (node.module or "")
            if node.level > 0 or top not in ALLOWED:
                faults.append((node.lineno, 0, node.col_offset, _imports(top)))
        elif isinstance(node, ast.Name) and node.id in BANNED:
            faults.append((node.lineno, 1, node.col_offset, f"uses {node.id}"))
    return faults


def _imports(top):
    return f"imports {top}: a strategy file may import numpy and math only"


def _missing(tree):
    # the parts a file must have at its top level, in the order they are checked
    assigned = set()
    defined = set()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            assigned.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.FunctionDef):
            defined.add(node.name)
    if "SETTINGS" not in assigned:
        yield "SETTINGS"
    for part in ("indicators", "buy", "sell"):
        if part not in defined:
            yield part
