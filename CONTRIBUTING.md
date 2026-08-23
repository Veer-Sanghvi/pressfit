# Contributing

This tool's whole value is being right. Contributions that strengthen that are wanted; everything else can wait.

Five-minute contribution: verify one fit against a source you have (handbook edition, standards excerpt, shop chart) and add a row to VERIFICATIONS.md. Disagreements are the most valuable rows; open an issue with your source and the numbers.

Bigger contributions, in rough priority:

- ANSI B4.1 inch fits (RC, LC, LT, LN, FN classes) as a parallel module.
- Shaft-basis fits (hole letters, h shafts).
- More shaft letters toward full ISO 286 coverage, added with published rows in the tests.
- A tolerance-zone diagram for the CLI or docs.

Ground rules: every new value arrives with a published reference in the PR description and a matching row in the tests. No formula-only values; the table is the spec. Zero runtime dependencies stays true. Keep prose in the house style (no em dashes, plain sentences).

Run the checks: `python -m pytest`.
