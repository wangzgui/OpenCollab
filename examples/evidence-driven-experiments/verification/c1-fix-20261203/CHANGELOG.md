# C1 production investigation record

- Started from fork `5ccac7cc`, with upstream core `0d041fac` unchanged.
- Rechecked main, PRs 257/280/281, contribution requirements and the bug form;
  current PR281 head `10a44072` still reproduces C1 in offline native probes.
- First test run: 75 passed, 8 failed. Seven failures were missing the required
  Agent system prompt in new fixtures; one assumed facade collection too early
  after Task cancellation. Fixture construction and the retention assertion were
  corrected. Actual resource-close requirements were retained. Raw failures remain.
- Added production ownership, pending-close observation and SDK/Workflow
  integration rather than applying the archived prototype as a pytest plugin.
  Initial candidate: 97 targeted checks passed, but that was insufficient coverage.
- Broad regression on the initial candidate exposed a genuine compatibility
  regression in unchanged custom-provider cancellation-completion tests. The
  first interrupted large run and all failures remain in the raw archive.
- Corrected the policy: native clients advertise close continuation, custom
  ports explicitly opt in, and unmodified legacy ports keep cancellation as a
  possible close signal. The original tests were not changed. Expanded targeted
  regression, including the lifecycle file and Agent runtime, passed 121 checks.
- A further compatibility probe passed on original main but failed on the
  candidate: cleanup observation accidentally hid the current provider execution
  Task. Narrowed self-exclusion to the new close owner only. The new regression
  plus all prior selected checks passed: 122 passed. Its failing candidate result
  and passing original control are retained.
- The first broad environment had Git 2.17.1 and a Windows-exported source tree.
  Direct failures included unsupported Git `--type=bool` and `bash\r`. A private
  Git 2.50.1 runtime and exact Linux checkouts were prepared without changing
  system configuration. The clean full regression is reported separately.
- Kept the original 30 EDMA run files and the research Token ledger unchanged.
  No paid inference, upstream publication or network/proxy configuration change.
- The launcher also initially omitted the virtual environment's Python from
  subprocess PATH. This was our verification-environment mistake, not a framework
  defect. With the proper development PATH, 103 of 117 previous failures passed;
  14 remained. Original-source controls and the final bounded four-group run
  are recorded separately. Earlier failures were retained, not relabelled green.

Research commits `18bfa473`, `374fcaf4` and `bfc06eae` correspond to production-only
commits `a5859fe3`, `0680f0ee` and `c2be6131`, respectively. The production branch starts directly
at upstream main and contains no EDMA history. The final reports distinguish the
initial candidate's failed validation from the corrected production candidate.
