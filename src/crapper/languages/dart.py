"""Dart functions and cyclomatic complexity.

Entries are top-level functions and class methods that have a body.
Constructors, abstract methods, and getters are not entries. A top-level
function's namespace is its library path without `.dart` (`lib/db`), and a
class method's is `lib/db.Db`. Closures and local functions stay inside the
enclosing function.
"""

from crapper.languages.treesitter import (
    child_of_type,
    complexity,
    end_line,
    node_text,
    parse,
    start_line,
)
from crapper.model import Function

_DECISIONS = {
    "if_statement",
    "for_statement",
    "while_statement",
    "do_statement",
    "catch_clause",
    "conditional_expression",
    "if_null_expression",
    "if_element",
    "for_element",
    "switch_statement_case",
}
_LOGIC = {"logical_and_operator", "logical_or_operator"}
_CONTAINERS = {
    "class_definition": "class_body",
    "mixin_declaration": "class_body",
    "extension_declaration": "extension_body",
}


def _is_decision(node) -> bool:
    if node.type in _LOGIC:
        return True
    if node.type == "switch_expression_case":
        return node.children[0].text != b"_"  # `_` is the wildcard default
    if node.type == "switch_statement_case":
        return node.children[1].text != b"_"  # `case _:` is the wildcard default
    if node.type == "conditional_assignable_selector":
        return node.children[0].type == "?."
    return node.type in _DECISIONS


def _skip(node) -> bool:
    return node.type == "class_body"


def _signature(node):
    if node.type == "function_signature":
        return node
    if node.type == "method_signature":
        return child_of_type(node, "function_signature")
    return None


def _scan(data: bytes, parent, owner: str, path: str, found: list[Function]) -> None:
    children = parent.children
    for index, child in enumerate(children):
        if child.type in _CONTAINERS:
            ident = child_of_type(child, "identifier")
            body = child_of_type(child, _CONTAINERS[child.type])
            if ident is not None and body is not None:
                _scan(data, body, f"{owner}.{node_text(data, ident)}", path, found)
            continue
        signature = _signature(child)
        if signature is None or index + 1 >= len(children):
            continue
        body = children[index + 1]
        ident = child_of_type(signature, "identifier")
        if body.type != "function_body" or ident is None:
            continue
        found.append(
            Function(
                name=node_text(data, ident),
                namespace=owner,
                complexity=complexity(body, _is_decision, _skip),
                start_line=start_line(child),
                end_line=end_line(body),
                path=path,
                language="dart",
            )
        )


def functions_in_source(
    source: str, path: str, project_root: str | None = None
) -> list[Function]:
    del project_root
    data, tree = parse(source, "dart")
    found: list[Function] = []
    _scan(data, tree.root_node, path.removesuffix(".dart"), path, found)
    return found
