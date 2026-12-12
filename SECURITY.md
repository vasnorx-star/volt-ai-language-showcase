# Security notes

## Current protections

VOLT is designed as a small educational interpreter. Its expression evaluator
uses an allowlist of Python AST node types. It accepts literals, variables,
arithmetic operators, and unary operators, while rejecting imports, function
calls, attribute access, and other Python syntax. It never calls Python's
`eval()` or `exec()` on VOLT source.

The `edit` feature is an explicit capability rather than an accidental side
effect of expression evaluation. Errors are converted into readable VOLT errors
instead of exposing a raw interpreter traceback to the user.

## Important limitation

VOLT is **not a sandbox**. The `edit` statement can access files available to the
operating-system account running the interpreter. A malicious or untrusted VOLT
file must not be run on a personal or production machine.

## Production hardening checklist

Before executing untrusted programs, a future release should:

1. Restrict file access to a dedicated workspace directory.
2. Run the interpreter as a low-privilege user or inside a container/VM.
3. Add CPU, memory, execution-time, and output-size limits.
4. Remove desktop and file capabilities from the core language runtime.
5. Pin and scan dependencies in continuous integration.
6. Add fuzz tests for the lexer/parser and adversarial tests for every capability.
7. Review the threat model and publish security advisories for confirmed issues.

## Reporting an issue

This repository is an educational prototype. For a security issue, contact the
repository owner privately before opening a public issue, and include a minimal
reproduction that does not destroy or disclose real data.
