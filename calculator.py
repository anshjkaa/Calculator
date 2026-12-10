import ast
import math
import operator
from typing import Union

Number = Union[int, float]
MAX_EXPRESSION_LENGTH = 256
MAX_EXPONENT = 100
MAX_ABS_RESULT = 1e308


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _evaluate_node(node: ast.AST) -> Number:
    """Evaluate the restricted arithmetic AST used by the web API."""
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        if abs(node.value) > MAX_ABS_RESULT:
            raise ValueError("Number is outside the supported range.")
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left, right = _evaluate_node(node.left), _evaluate_node(node.right)
        if isinstance(node.op, (ast.Div, ast.Mod)) and right == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError("Exponent is too large.")
        try:
            result = _BINARY_OPERATORS[type(node.op)](left, right)
        except (OverflowError, ValueError, ZeroDivisionError) as error:
            if isinstance(error, ZeroDivisionError):
                raise ZeroDivisionError("Cannot divide by zero.") from error
            raise ValueError("Result is outside the supported range.") from error
        return _finite(result)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        result = _UNARY_OPERATORS[type(node.op)](_evaluate_node(node.operand))
        return _finite(result)
    raise ValueError("Invalid expression.")


def _finite(value: Number) -> Number:
    if type(value) not in (int, float):
        raise ValueError("Result is outside the supported range.")
    try:
        finite = math.isfinite(value) and abs(value) <= MAX_ABS_RESULT
    except OverflowError as error:
        raise ValueError("Result is outside the supported range.") from error
    if not finite:
        raise ValueError("Result is outside the supported range.")
    return value


def evaluate_expression(expression: str) -> Number:
    """Safely evaluate basic arithmetic without executing Python code."""
    if (
        not isinstance(expression, str)
        or not expression.strip()
        or len(expression) > MAX_EXPRESSION_LENGTH
    ):
        raise ValueError("Invalid expression.")
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError, MemoryError) as error:
        raise ValueError("Invalid expression.") from error
    return _finite(_evaluate_node(tree))


def add(first_number: Number, second_number: Number) -> Number:
    return _finite(first_number + second_number)


def subtract(first_number: Number, second_number: Number) -> Number:
    return _finite(first_number - second_number)


def multiply(first_number: Number, second_number: Number) -> Number:
    return _finite(first_number * second_number)


def divide(first_number: Number, second_number: Number) -> float:
    if second_number == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return _finite(first_number / second_number)


def modulus(first_number: Number, second_number: Number) -> Number:
    if second_number == 0:
        raise ZeroDivisionError("Cannot find a remainder with zero.")
    return _finite(first_number % second_number)


def power(first_number: Number, second_number: Number) -> Number:
    if abs(second_number) > MAX_EXPONENT:
        raise ValueError("Exponent is too large.")
    try:
        return _finite(first_number ** second_number)
    except (OverflowError, ValueError) as error:
        raise ValueError("Result is outside the supported range.") from error


def square_root(number: Number) -> float:
    if number < 0:
        raise ValueError("Cannot find the square root of a negative number.")
    return _finite(math.sqrt(number))


def get_number(prompt: str) -> float:
    """Ask for a number until the user enters a valid integer or decimal."""
    while True:
        try:
            number = float(input(prompt))
            if not math.isfinite(number):
                raise ValueError
            return number
        except ValueError:
            print("Please enter a valid number.")


def show_menu() -> None:
    print("\nPython Calculator")
    print("1. Addition")
    print("2. Subtraction")
    print("3. Multiplication")
    print("4. Division")
    print("5. Modulus")
    print("6. Power")
    print("7. Square root")
    print("8. Exit")


def main() -> None:
    while True:
        show_menu()
        choice = input("Choose an option (1-8): ").strip()

        if choice == "8":
            print("Goodbye!")
            break

        if choice not in {"1", "2", "3", "4", "5", "6", "7"}:
            print("Invalid menu choice. Please choose a number from 1 to 8.")
            continue

        if choice == "7":
            number = get_number("Enter a number: ")
            try:
                result = square_root(number)
                print(f"Result: {result}")
            except ValueError as error:
                print(error)
            continue

        first_number = get_number("Enter the first number: ")
        second_number = get_number("Enter the second number: ")

        try:
            if choice == "1":
                result = add(first_number, second_number)
            elif choice == "2":
                result = subtract(first_number, second_number)
            elif choice == "3":
                result = multiply(first_number, second_number)
            elif choice == "4":
                result = divide(first_number, second_number)
            elif choice == "5":
                result = modulus(first_number, second_number)
            else:
                result = power(first_number, second_number)

            print(f"Result: {result}")
        except (ValueError, ZeroDivisionError) as error:
            print(error)


if __name__ == "__main__":
    main()
