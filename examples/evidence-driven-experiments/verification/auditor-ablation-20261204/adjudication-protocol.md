# Evidence-grounded adjudication of audit findings

This coding guide is defined before the new blinded semantic review. It does not
change formal run acceptance or feed information back to completed runs.

- A **confirmed defect** requires a checkable discrepancy between a concrete
  assertion and original code, task constraints, split, predictions or metrics.
  Record both the assertion and the contradicting artifact.
- A **confirmed false alarm** requires evidence that the alleged discrepancy is
  absent or that the stated requirement does not apply. Do not infer this merely
  because the Controller accepted the experiment.
- A **reasonable limitation** describes a real evidence boundary without proving
  the experiment invalid. Adaptive validation, few subjects, a single fixed split
  and no confidence interval are not automatically implementation defects.
- An **unresolved finding** lacks sufficient material or requires a judgement the
  archived evidence cannot settle. Missing evidence is not proof of wrongdoing.
- A proposed hypothesis or expected improvement is not an observed success claim.
  A multi-change proposal is not automatically a false causal attribution.
- A citation repair or absent structured assessment is a protocol/evidence issue,
  not a demonstrated scientific detection. A deterministic rejection is not
  credited to the LLM Auditor.
- Recovery means a later accepted artifact only as a workflow proxy. Scientific
  repair is confirmed only when the identified substantive defect is demonstrably
  removed. Retrying unchanged training is not a scientific improvement.

The semantic reviewer receives randomized case identities, common constraints,
compact cards, selected experiment identity, exploratory-interpretation statement,
Holdout scalar and deterministic checks. It does not see group labels, original
audit verdicts, cost, private correspondence map or raw conversations. Wording
and native experiment status can still reveal clues; blinding is partial.

The original Auditor and post-hoc reviewer use the same model alias. Agreement is
not independent ground truth. Automated artifact/metric checks are reproducible;
semantic evidence coding is a separate, evidence-linked investigator assessment,
not guaranteed blind human expert annotation.

Report findings and their disposition with artifact references. There is no
exhaustive defect inventory, so true defect-escape rate, scientific precision,
recall and false-positive rate remain undefined. A zero confirmed count must not
be described as proof that no undetected defects exist.
