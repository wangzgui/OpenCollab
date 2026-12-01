# Development failures and attribution

1. A floating-point division truncated a 1,000-token cost authorization to 999.
   The application now uses Decimal arithmetic for the monetary/token ceiling;
   the boundary is covered by the budget test.
2. Reusing identical candidate source without experiment/attempt identity led to
   repeated-call handling in the single-session test. The tool contract now names
   the current experiment and attempt, validates them, and reports actual repository
   writes through native tool observations. This is application integration work,
   not evidence of a framework bug.
3. A zero exit code was followed by empty published outputs when collecting a
   running container's tmpfs with `docker cp`. Deterministic verification rejected
   the result. Collection now streams a bounded archive from the container and
   rejects traversal, links and oversized members. Actual Docker regression tests
   cover valid output recovery and a hostile symlink.
4. Type-only model checks could miss undeclared parameter changes. The trusted
   worker now checks resolved estimator defaults and the declared preprocessing
   protocol, with actual negative execution cases for mismatched model class,
   imputation and undeclared model overrides.

The old failing development logs are not presented as current passing runs.
The retained recovery acceptance trace is an intentional wrong-estimator test;
its code, rejection, repair and final result are all labeled accordingly.

The observed upstream authored-child wait failure is recorded separately in the
verification README. Attribution is unresolved; it is not used as the project's
required upstream issue or as a claimed framework improvement.
