import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from checker import check_code  # noqa: E402


class CheckerTests(unittest.TestCase):
    def test_correct_code_runs_and_returns_output(self):
        result = check_code('print("hello")')
        self.assertTrue(result.syntax_ok)
        self.assertIsNone(result.error)
        self.assertEqual(result.output, "hello\n")

    def test_syntax_error_reports_line_number(self):
        result = check_code('x = 1\nprint(int(input(')
        self.assertFalse(result.syntax_ok)
        self.assertIn("line 2", result.error)
        self.assertEqual(result.output, "")

    def test_runtime_error_is_reported(self):
        result = check_code('print(int("abc"))')
        self.assertTrue(result.syntax_ok)
        self.assertIn("ValueError", result.error)

    def test_input_is_fed_from_stdin(self):
        code = 'name = input()\nage = int(input())\nprint(f"Hi {name}, you are {age} years old.")'
        result = check_code(code, stdin_text="Cherry\n20\n")
        self.assertIsNone(result.error)
        self.assertEqual(result.output, "Hi Cherry, you are 20 years old.\n")

    def test_wrong_input_gives_error(self):
        code = "age = int(input())"
        result = check_code(code, stdin_text="abc\n")
        self.assertIn("ValueError", result.error)

    def test_endless_loop_times_out(self):
        result = check_code("while True:\n    pass")
        self.assertTrue(result.syntax_ok)
        self.assertIn("longer than 3 seconds", result.error)


if __name__ == "__main__":
    unittest.main()
