Local braces security fork

This private MIT-licensed fork retains braces 3.0.3 behavior for normal glob
patterns and rejects structural nesting beyond 128 with a controlled SyntaxError.
The fixed bound also protects direct AST walkers, array helpers and cyclic
ancestor chains. Caller options cannot raise or disable it. Escaped, quoted and
character-class brace/parenthesis text does not count as structural nesting.

Upstream had no published fix for CVE-2026-93687 when checked on 18 October 2026.
The package has a distinct local name/version so it is not represented as an
upstream release. A zero npm audit result does not establish upstream clearance;
the code patch, security tests and provenance establish the local mitigation.

Install as devDependency braces=file:vendor/braces and override braces=$braces.
The direct dependency reference makes npm lock the local package and its runtime
dependencies correctly; a transitive-only relative file override does not.

PROVENANCE.json records registry integrity, pinned source archive hashes, exact
source/test hashes and original/patched 764-case upstream test results. LICENSE
retains the upstream copyright and MIT terms. Run tests/braces-security.test.mjs
for current security and actual installed transitive-consumer regressions.
