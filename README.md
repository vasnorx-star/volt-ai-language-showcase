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

## Roadmap to VOLT 0.2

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
