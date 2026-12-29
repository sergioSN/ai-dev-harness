# Review notes

Compare the feature branch against its main base with git diff. Review the
catalog and test inputs separately from the scoring logic and usage guides.

- A1. The examples report improved and unchanged. Mismatched comparisons fail.
- A2. A scalar baseline initially counted as an improvement. The regression
  now rejects it. Unexpected activation and stale validator digests cannot pass.
- A3. Unknown and skipped observations produce distinct results.
- A4. The schema rejects floating revisions, global scope and extra commands.
- H1. Source review and a separately authorized pilot remain required.

Verified both CLI examples and catalog, 81 Python tests, 16 evaluation tests,
10 shell suites and syntax checks. No live session or SDK run was performed.
