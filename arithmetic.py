"""A bounded arithmetic tool for multi-step integer expressions."""
import ast
import math
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def compound_expression(prompt):
    parts = prompt.strip().split(maxsplit=1)
    if len(parts) != 2 or parts[0].lower() != "calculate":
        return None
    expr = parts[1].strip()
    if len(expr) > 200 or not re.fullmatch(r"[\d\s()+*/-]+", expr):
        return None
    try:
        tree = ast.parse(expr, mode="eval")
    except (ValueError, SyntaxError, RecursionError):
        return None
    nodes = list(ast.walk(tree))
    if len(nodes) > 60 or not any(isinstance(n, ast.BinOp) for n in nodes):
        return None
    if not ("(" in expr or sum(isinstance(n, ast.BinOp) for n in nodes) > 1):
        return None
    return tree.body


def evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        value = node.value
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = evaluate(node.operand)
        if isinstance(node.op, ast.USub):
            value = -value
    elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
        value = OPS[type(node.op)](evaluate(node.left), evaluate(node.right))
    else:
        raise ValueError("Unsupported arithmetic")
    if abs(value) > 10**100 or not math.isfinite(value):
        raise ValueError("Out of range")
    return value


def run_expression_tool(prompt):
    node = compound_expression(prompt)
    if node is None:
        return None
    try:
        return evaluate(node)
    except (ArithmeticError, ValueError):
        return None
