import math

import pytest

from calculator import (
    add,
    divide,
    evaluate_expression,
    main,
    modulus,
    multiply,
    power,
    square_root,
    subtract,
)


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3", 5),
        ("9 - 4", 5),
        ("6 * 7", 42),
        ("20 / 4", 5),
        ("17 % 5", 2),
        ("2 ** 8", 256),
        ("81 ** 0.5", 9),
        ("-2.5 + 1", -1.5),
        ("(2 + 3) * 4", 20),
    ],
)
def test_evaluate_expression_supports_calculator_operations(expression, expected):
    assert evaluate_expression(expression) == expected


def test_operation_helpers():
    assert add(2, 3) == 5
    assert subtract(2, 3) == -1
    assert multiply(2, 3) == 6
    assert divide(6, 2) == 3
    assert modulus(7, 3) == 1
    assert power(2, 3) == 8
    assert square_root(9) == 3


@pytest.mark.parametrize("expression", ["", "   ", "2 // 2", "__import__('os')", "[1, 2]"])
def test_invalid_expressions_are_rejected(expression):
    with pytest.raises(ValueError, match="Invalid expression"):
        evaluate_expression(expression)


def test_division_and_modulus_by_zero_are_rejected():
    with pytest.raises(ZeroDivisionError, match="divide by zero"):
        evaluate_expression("1 / 0")
    with pytest.raises(ZeroDivisionError, match="divide by zero"):
        evaluate_expression("1 % 0")


def test_negative_square_root_is_rejected():
    with pytest.raises(ValueError, match="negative"):
        square_root(-1)


@pytest.mark.parametrize(
    "expression",
    [
        "2 ** 101",
        "2 ** -101",
        "1e309",
        "10 ** 400",
        "10 ** 100 * 10 ** 100 * 10 ** 100 * 10 ** 100",
    ],
)
def test_large_values_and_exponents_are_bounded(expression):
    with pytest.raises(ValueError):
        evaluate_expression(expression)


def test_non_numeric_ast_nodes_are_rejected():
    with pytest.raises(ValueError, match="Invalid expression"):
        evaluate_expression("True + 1")


def test_complex_results_are_rejected():
    with pytest.raises(ValueError, match="supported range"):
        evaluate_expression("(-1) ** 0.5")


def test_terminal_power_errors_are_reported_without_crashing(monkeypatch, capsys):
    inputs = iter(["6", "-1", "0.5", "8"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(inputs))

    main()

    output = capsys.readouterr().out
    assert "Result is outside the supported range." in output
    assert "Goodbye!" in output


def test_non_finite_results_are_rejected():
    with pytest.raises(ValueError, match="supported range"):
        evaluate_expression("1e308 * 10")


def test_decimal_result_is_finite():
    result = evaluate_expression("1 / 3")
    assert math.isfinite(result)
