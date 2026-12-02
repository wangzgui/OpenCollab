# EDMA-5 final failure and recovery analysis

All 30 cells are retained; 27 delivered, three failed at the provider boundary.
No failed cell was rerun. The frozen scientific application was not tuned after
observing scores. The initial application credential-lifecycle incident and
later standing accounting amendment remain explicit operational exceptions.

## Failure counts and denominators

The typed event extractor reports planning=13, budget_exhaustion=1,
infrastructure=3 and evidence dispositions=3. These are event counts, not disjoint
run failures. Native stop reasons comprise 21 max-experiment completions, three
planning limits, two loop-protection stops, one budget stop and three Provider
failures. Six successful deliveries therefore did not finish all three search
opportunities. All 90 scheduled opportunities remain in completion denominators.

The three connection failures are T4-r1-multi (APIConnectionError, 9,986 unknown
reserved tokens), T5-r1-single (APITimeoutError, 13,262), and T5-r1-multi
(APIConnectionError, 10,632). Actual usage is unknown; reservations remain
charged. Their predictive metrics stay missing. These failures are not evidence
that a model's scientific plan was wrong or an OpenCollab bug existed.
Readiness tests exposed intermittent TLS failures, but the root cause was not
proved. OS network settings were never changed. After the third incident,
subsequent 342 model requests all returned measured usage.

## Recovery quality

Single had 12 evidence-only repair events and zero code repairs. Multi had four
code repairs, all on identical Runner input hashes after deterministic validation
had already passed. Three were caused by an absent valid Auditor assessment,
one by an audit false alarm; all four repeat metrics are identical. This is a
remaining EDMA application/interaction recovery weakness, not a demonstrated
framework defect. Evidence citations can be syntactically valid yet misread.

T5-r2-multi/e002's first audit rejected a quadratic feature because the normal
PolynomialFeatures step was passthrough. The trusted product transform already
created temp*temp as __derived_0, visible in the first execution's pipeline.
The unchanged second attempt was accepted. This manually verified false alarm
does not supply a population false-positive rate; other audits lack adjudicated
ground truth. Precision, scientific recall and diagnosis accuracy remain NA.

T2-r1-single and T5-r2-single retained their best accepted candidate after loop
stops. T3-r1-single consumed 188,321 of 200K tokens and stopped because the next
input reservation required 12,895 with only 11,679 left. This is conservative
budget admission, not proof of a framework implementation defect; the already
accepted scheme was still finalized without another LLM request.

## Evidence and attribution

See [all raw runs](live-edma5-formal/index.json),
[retraining input comparisons](edma5/final-results/retraining-forensics.json),
[typed event counts](edma5/final-results/failure_analysis.json),
[credential incident](edma5/formal-interruption.md),
[provider pause](edma5/provider-connection-pause.md), and
[standing policy](edma5/standing-policy-note.md).
Preparation/compatibility failures remain in their original extracts and Git
history; their tokens are not relabeled as formal task attempts. Artificial audit
cases from V0.2 were not presented as newly discovered framework defects, and no
upstream issue or PR was created.
