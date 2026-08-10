import math
from langchain.tools import tool


@tool
def addition(a: float, b: float) -> float:
    """Add two numbers."""
    print ("add tool")
    return a + b


@tool
def subtraction(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@tool
def multiplication(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@tool
def division(a: float, b: float) -> float:
    """Divide a by b."""

    if b == 0:
        raise ValueError("Cannot divide by zero.")

    return a / b


@tool
def power(base: float, exponent: float) -> float:
    """Calculate base raised to the power of exponent."""
    return base ** exponent


@tool
def modulus(a: float, b: float) -> float:
    """Calculate the remainder when a is divided by b."""

    if b == 0:
        raise ValueError("Cannot calculate modulus by zero.")

    return a % b


@tool
def square_root(number: float) -> float:
    """Calculate the square root of a number."""

    if number < 0:
        raise ValueError(
            "Cannot calculate square root of a negative number."
        )

    return math.sqrt(number)


@tool
def percentage(value: float, percent: float) -> float:
    """Calculate the given percentage of a value."""

    return (value * percent) / 100


@tool
def average(numbers: list[float]) -> float:
    """Calculate the average of a list of numbers."""

    if not numbers:
        raise ValueError(
            "The list cannot be empty."
        )

    return sum(numbers) / len(numbers)


# All mathematical tools
MATH_TOOLS = [
    addition,
    subtraction,
    multiplication,
    division,
    power,
    modulus,
    square_root,
    percentage,
    average,
]