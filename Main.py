"""Simple interactive calculator with input validation."""

import math

OPERATIONS = ("+", "-", "*", "/")
MAX_ATTEMPTS = 3


def parse_number(text):
    """Convert user text to a finite float, or raise ValueError with a readable message."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Input cannot be empty.")
    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError(f"'{cleaned}' is not a valid number.") from None
    if not math.isfinite(value):
        raise ValueError("Please enter a finite number (not inf or nan).")
    return value


def parse_operation(text):
    """Return the operator symbol if valid, or raise ValueError."""
    cleaned = text.strip()
    if cleaned not in OPERATIONS:
        raise ValueError(f"'{cleaned}' is not a valid operation. Choose one of: {', '.join(OPERATIONS)}")
    return cleaned


def calculate(num1, num2, operation):
    """Apply operation to the two numbers. Raises ZeroDivisionError or ValueError."""
    if operation == "+":
        result = num1 + num2
    elif operation == "-":
        result = num1 - num2
    elif operation == "*":
        result = num1 * num2
    elif operation == "/":
        if num2 == 0:
            raise ZeroDivisionError("You cannot divide by zero!")
        result = num1 / num2
    else:
        raise ValueError(f"Unsupported operation: {operation!r}")
    if not math.isfinite(result):
        raise ValueError("Result is too large to represent.")
    return result


def prompt(message, parser, input_func=input, max_attempts=MAX_ATTEMPTS):
    """Ask until parser accepts the input; give up after max_attempts invalid tries."""
    for attempt in range(1, max_attempts + 1):
        try:
            return parser(input_func(message))
        except ValueError as err:
            remaining = max_attempts - attempt
            suffix = f" ({remaining} attempt(s) left)" if remaining else ""
            print(f"Error: {err}{suffix}")
    raise ValueError("Too many invalid attempts.")


def main(input_func=input):
    print("--- Simple Python Calculator ---")
    try:
        num1 = prompt("Enter your first number: ", parse_number, input_func)
        num2 = prompt("Enter your second number: ", parse_number, input_func)

        print("\nChoose an operation:")
        print("+ : Add")
        print("- : Subtract")
        print("* : Multiply")
        print("/ : Divide")
        operation = prompt("Enter the symbol (+, -, *, /): ", parse_operation, input_func)

        result = calculate(num1, num2, operation)
    except (ValueError, ZeroDivisionError) as err:
        print(f"\nError: {err}")
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled. Exiting.")
        return 1

    print(f"\nResult: {num1} {operation} {num2} = {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
