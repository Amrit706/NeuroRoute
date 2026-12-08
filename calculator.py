import re

def run_calculator(prompt):
    match = re.fullmatch(
        r"calculate\s+(-?\d+)\s*([+\-*/])\s*(-?\d+)",
        prompt.strip().lower(),
    )

    if match is None:
        return None

    left_text, operator, right_text = match.groups()
    left = int(left_text)
    right = int(right_text)

    if operator == "+":
        return left + right
    elif operator == "-":
        return left - right
    elif operator == "*":
        return left * right
    elif operator == "/":
        if right == 0:
            return None
        else:
            return left / right