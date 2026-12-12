import unittest

from volt import Interpreter, VoltError


class VoltLanguageTests(unittest.TestCase):
    def test_variables_and_math(self):
        program = "let a = 8\nlet b = 4\nsay a * b + 2"
        self.assertEqual(Interpreter().run(program), ["34"])

    def test_strings(self):
        self.assertEqual(Interpreter().run('say "VOLT"'), ["VOLT"])

    def test_unknown_variable_is_friendly(self):
        with self.assertRaisesRegex(VoltError, "line 1: unknown variable: missing"):
            Interpreter().run("say missing")

    def test_unsupported_code_is_rejected(self):
        with self.assertRaises(VoltError):
            Interpreter().run("say __import__('os').getcwd()")

    def test_edit_requires_a_string(self):
        with self.assertRaisesRegex(VoltError, "edit needs a filename string"):
            Interpreter().run("edit 123")


if __name__ == "__main__":
    unittest.main()
