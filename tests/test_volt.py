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

    def test_conditionals_and_comparisons(self):
        program = "let score = 8\nif score >= 5\n    say \"pass\"\nend"
        self.assertEqual(Interpreter().run(program), ["pass"])

    def test_repeat(self):
        program = "repeat 3\n    say \"volt\"\nend"
        self.assertEqual(Interpreter().run(program), ["volt", "volt", "volt"])

    def test_nested_blocks(self):
        program = "repeat 2\n    if 1 == 1\n        say \"ok\"\n    end\nend"
        self.assertEqual(Interpreter().run(program), ["ok", "ok"])

    def test_repeat_requires_non_negative_integer(self):
        with self.assertRaisesRegex(VoltError, "repeat needs a non-negative integer"):
            Interpreter().run("repeat -1\n    say \"no\"\nend")

    def test_booleans_lists_and_else(self):
        program = "let ready = true\nlet items = [1, 2, 3]\nif ready and 2 < 3\n    say items\nelse\n    say \"no\"\nend"
        self.assertEqual(Interpreter().run(program), ["[1, 2, 3]"])

    def test_functions_and_return(self):
        program = "fn double(value)\n    return value * 2\nend\nsay double(6)"
        self.assertEqual(Interpreter().run(program), ["12"])

    def test_return_outside_function_is_rejected(self):
        with self.assertRaisesRegex(VoltError, "return can only be used inside a function"):
            Interpreter().run("return 1")


if __name__ == "__main__":
    unittest.main()
