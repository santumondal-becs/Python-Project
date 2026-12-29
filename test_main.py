import io
import unittest
from contextlib import redirect_stdout

import Main


def fake_input(*answers):
    """Return an input() replacement that yields the given answers in order."""
    it = iter(answers)
    return lambda _message="": next(it)


def run_main(*answers):
    out = io.StringIO()
    with redirect_stdout(out):
        code = Main.main(fake_input(*answers))
    return code, out.getvalue()


class ParseNumberTests(unittest.TestCase):
    def test_valid_numbers(self):
        self.assertEqual(Main.parse_number("5"), 5.0)
        self.assertEqual(Main.parse_number("-3.5"), -3.5)
        self.assertEqual(Main.parse_number("  2e3  "), 2000.0)

    def test_empty_input_rejected(self):
        for text in ("", "   "):
            with self.assertRaisesRegex(ValueError, "empty"):
                Main.parse_number(text)

    def test_non_numeric_rejected(self):
        for text in ("abc", "1,000", "5x", "--5"):
            with self.assertRaisesRegex(ValueError, "not a valid number"):
                Main.parse_number(text)

    def test_non_finite_rejected(self):
        for text in ("inf", "-inf", "nan", "1e999"):
            with self.assertRaisesRegex(ValueError, "finite"):
                Main.parse_number(text)


class ParseOperationTests(unittest.TestCase):
    def test_valid_operations(self):
        for op in ("+", "-", "*", "/"):
            self.assertEqual(Main.parse_operation(op), op)
        self.assertEqual(Main.parse_operation("  * "), "*")

    def test_invalid_operations(self):
        for text in ("", "x", "%", "++", "add"):
            with self.assertRaisesRegex(ValueError, "not a valid operation"):
                Main.parse_operation(text)


class CalculateTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(Main.calculate(6, 3, "+"), 9)
        self.assertEqual(Main.calculate(6, 3, "-"), 3)
        self.assertEqual(Main.calculate(6, 3, "*"), 18)
        self.assertEqual(Main.calculate(6, 3, "/"), 2)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            Main.calculate(1, 0, "/")

    def test_overflow(self):
        with self.assertRaisesRegex(ValueError, "too large"):
            Main.calculate(1e308, 1e308, "*")

    def test_unknown_operation(self):
        with self.assertRaises(ValueError):
            Main.calculate(1, 2, "%")


class PromptTests(unittest.TestCase):
    def test_retries_until_valid(self):
        out = io.StringIO()
        with redirect_stdout(out):
            value = Main.prompt("> ", Main.parse_number, fake_input("abc", "", "7"))
        self.assertEqual(value, 7.0)
        self.assertEqual(out.getvalue().count("Error:"), 2)

    def test_gives_up_after_max_attempts(self):
        with redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "Too many"):
                Main.prompt("> ", Main.parse_number, fake_input("a", "b", "c"), max_attempts=3)


class MainTests(unittest.TestCase):
    def test_successful_calculation(self):
        code, out = run_main("10", "4", "-")
        self.assertEqual(code, 0)
        self.assertIn("Result: 10.0 - 4.0 = 6.0", out)

    def test_recovers_from_bad_input(self):
        code, out = run_main("ten", "10", "2", "%", "/")
        self.assertEqual(code, 0)
        self.assertIn("Result: 10.0 / 2.0 = 5.0", out)

    def test_divide_by_zero_message(self):
        code, out = run_main("1", "0", "/")
        self.assertEqual(code, 1)
        self.assertIn("cannot divide by zero", out)

    def test_too_many_invalid_attempts(self):
        code, out = run_main("x", "y", "z")
        self.assertEqual(code, 1)
        self.assertIn("Too many invalid attempts", out)

    def test_eof_handled(self):
        def eof(_message=""):
            raise EOFError
        out = io.StringIO()
        with redirect_stdout(out):
            code = Main.main(eof)
        self.assertEqual(code, 1)
        self.assertIn("Input cancelled", out.getvalue())


if __name__ == "__main__":
    unittest.main()
