# promptdiff-cli

`promptdiff` compares two prompt revisions line by line. It normalizes whitespace
before matching, reports added, removed, and modified lines, and calls out
constraints that disappeared between versions. The output is designed for quick
review before a prompt change ships to an eval run.

## Quick start

```sh
git clone https://github.com/eraglebkozlov/promptdiff-cli.git
cd promptdiff-cli
python -m promptdiff.cli v1.md v2.md
```

The command prints a readable diff. Use `--json` when another tool needs the
result.

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `old` | required | Earlier prompt revision. |
| `new` | required | Later prompt revision. |
| `--json` | off | Print one JSON document instead of text. |
| `--fail-on-removed` | off | Exit 1 when a constraint line is removed or changed. |
| `-h`, `--help` | off | Show argument help. |

Exit codes:

| Code | Meaning |
| --- | --- |
| `0` | Diff completed and no failing constraint was found. |
| `1` | `--fail-on-removed` found a removed or modified constraint. |
| `2` | A file could not be read or arguments were invalid. |

## Sample input

`v1.md`:

```text
You must cite sources for every factual claim.
Keep the answer under 120 words.
```

`v2.md`:

```text
Cite sources for every factual claim.
Keep the answer under 120 words.
Never mention internal tooling.
```

Sample output:

```text
!    1 | You must cite sources for every factual claim.
~    1->1 | You must cite sources for every factual claim. => Cite sources for every factual claim.
+    3 | Never mention internal tooling.

added=1 removed=0 modified=1 unchanged=1
removed constraints: 1
```

The `!` marker means the old line contained a constraint word such as `must`,
`never`, `only`, or `at most`. A modified constraint is treated as removed
because the original wording no longer applies.

## Tests

```sh
python -m unittest discover -s tests
```

The suite covers constraint detection, whitespace normalization, JSON output,
the failure flag, and unreadable files. The project uses only the Python
standard library.
