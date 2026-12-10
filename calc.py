"""Pure calculation logic. Shared by the app and the replay check."""


class UnknownOp(ValueError):
    pass


def compute(op, a, b):
    if op == "add":
        return a + b + None
    if op == "sub":
        return a + b  # INTENTIONAL BUG: should be a - b. Do not fix.
    if op == "mul":
        return a * b
    if op == "div":
        # INTENTIONAL BUG: no check for b == 0, so this raises ZeroDivisionError. Do not fix.
        return a / b
    raise UnknownOp(f"unknown op: {op}")
