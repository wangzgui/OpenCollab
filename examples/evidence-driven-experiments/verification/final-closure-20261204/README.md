# Final closure evidence — 4 December 2026

Publication update: [upstream Issue #285](https://github.com/RISE-X-Lab/OpenCollab/issues/285)
was created after explicit approval. See the [publication receipt](issue-publication.md).
No maintainer comments were present at readback; feedback is pending. Historical
validation snapshots retain their pre-publication state. No PR was created.

- [C1 final review](c1-final-review.zh-CN.md)
- [Issue final draft](issue-final.md)
- [Exact source/results manifest](validation-summary.json)
- [Invocations](commands.json)
- [Comparison and focused logs](raw-results/)
- [Upstream search](upstream-check.json) and [related PRs](upstream-related.json)

Reuse [run_comparison.py](../c1-fix-20261203/run_comparison.py):

```bash
python ../c1-fix-20261203/run_comparison.py --source main=/path/to/main --source pr281-latest=/path/to/pr281 --source patched=/path/to/c2be6131 --output /tmp/c1-final
```

Exact focused test selection is in commands.json. The old source-checked offline test launcher
denies non-loopback connections. Reproduction uses the existing unchanged native Session/client
and TCP probes; normal controls and all failures are retained. Expected failures on unpatched
sources are not passing regression tests. No real API Key or dataset is needed.

Production patch applies to main 0d041fac; PR281 was tested, not merged or patched.
Historical full regression was not green. No new full-suite run was made here.
