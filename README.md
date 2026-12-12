# VOLT — an AI-built programming language experiment

VOLT is a tiny programming language created as a demonstration of what AI can
do when it collaborates with a human. The goal is not to compete with Python;
the goal is to make language design visible and approachable.

## Try it

```bash
python3 volt.py examples/hello.volt
```

Expected output:

```text
Hello from VOLT!
AI + human direction
42
```

## How to use VOLT

1. Open a terminal and enter the project folder.

   ```bash
   cd VOLT_Language_Showcase
   ```

2. Create a file ending in `.volt`, such as `hello.volt`.

3. Add VOLT instructions:

   ```volt
   let name = "VOLT"
   let answer = 6 * 7
   say name
   say answer
   ```

4. Run the file:

   ```bash
   python3 volt.py hello.volt
   ```

5. Use `let` to save a value, `say` to print it, `if ... end` for a decision,
   and `repeat ... end` to repeat instructions.

Example:

```volt
let score = 8

if score >= 5
    say "Passed"
end

repeat 2
    say "Learning VOLT"
end
```

For the desktop note editor, run `python3 volt.py examples/editor.volt`.

## Browser playground

People can try VOLT without installing Python by opening
[`docs/index.html`](docs/index.html) in a browser. It is a client-side
playground with examples, output, and friendly errors. It currently covers the
0.2 core while the Python interpreter contains the full 0.3 feature set. The
`docs` folder is also ready to be enabled as a GitHub Pages site.

The playground includes a visible security explanation. VOLT code stays in the
browser, uses an allowlisted parser, and writes output as plain text. It does not
provide file, cookie, account, or network access.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## The language so far

```volt
let name = "Ada"
let answer = 6 * 7
say name
say answer
```

VOLT currently supports variables, numbers, strings, arithmetic, comments, an
explicit desktop editor command, and friendly line-numbered errors. The
interpreter is deliberately small enough to read in one sitting.

## Quick text editor

If Python has Tk support installed, run:

```bash
python3 volt.py examples/editor.volt
```

That opens a small editor for `my-first-volt-note.txt`. Write a note, press
**Save**, and close the window. The `edit` command is intentionally explicit:
ordinary VOLT expressions do not read or write files.

## How VOLT stays secure

The interpreter uses a small allowlist instead of executing VOLT text as Python:

- Expressions are parsed into an abstract syntax tree and only approved literal,
  variable, arithmetic, and unary nodes are evaluated.
- Python `eval`, `exec`, imports, function calls, and attribute access are not
  available to VOLT programs.
- File access happens only through the explicit `edit` statement.
- Invalid syntax and unknown variables produce controlled errors with line
  numbers.
- Tests verify that an attempted import expression is rejected.

These protections make the demo safer to inspect, but they do not make VOLT a
security sandbox. The current `edit` command can read or write any path that the
current operating-system user can access. Only run trusted `.volt` files.

Before calling this a production 1.0 runtime, add operating-system sandboxing,
workspace path restrictions, resource limits, dependency scanning, and a formal
security review. See [SECURITY.md](SECURITY.md) for the threat model and release
checklist.

## Why this demonstrates AI-assisted building

This repository shows a complete loop rather than a single generated snippet:

1. Define a language idea and its boundaries.
2. Generate a minimal interpreter.
3. Create examples that explain the syntax.
4. Add tests for normal behavior and rejected behavior.
5. Run the project locally and publish the result for people to inspect.

The human decides the purpose, scope, and acceptance criteria. AI helps draft,
explain, test, and iterate on the implementation. Every file is intentionally
short and reviewable.

## VOLT 0.2 update

VOLT now supports conditions and repetition:

```volt
let score = 8

if score >= 5
    say "Passed"
end

repeat 3
    say "VOLT is growing"
end
```

Run the new example with:

```bash
python3 volt.py examples/control.volt
```

## VOLT 0.3 core update

The core language now also supports booleans, lists, logical operators, `else`,
functions, and return values:

```volt
fn double(value)
    return value * 2
end

if true and 2 < 3
    say double(6)
else
    say "Nope"
end
```

Try the complete example with:

```bash
python3 volt.py examples/core.volt
```

More examples:

```bash
python3 volt.py examples/decisions.volt
python3 volt.py examples/functions.volt
python3 volt.py examples/lists_and_loops.volt
```

These examples are designed to be edited. Change the values, add a `say` line,
or change a repeat count and run them again.

## Roadmap to VOLT 0.4

- Add `if` and `repeat` statements.
- Add a tokenizer and parser so syntax errors become more precise.
- Add a `volt` command-line entry point.
- Add a browser playground.
- Document design decisions and rejected features.

## Project status

This is an educational prototype, not a secure general-purpose runtime. Do not
run untrusted VOLT programs as a system user until a real sandbox exists.

## License

MIT — see `LICENSE`.
