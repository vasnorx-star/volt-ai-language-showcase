# Security notes

VOLT is an educational interpreter. It is not a sandbox and should not execute
untrusted programs. The current implementation restricts expression evaluation
to a small allowlist, but that is not a substitute for operating-system-level
isolation.

Security issues should be reported privately to the repository owner before a
public issue is opened.
