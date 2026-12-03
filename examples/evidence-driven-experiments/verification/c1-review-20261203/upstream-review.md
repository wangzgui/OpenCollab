# Upstream duplicate review

Checked 2026-12-03. Main remains 0d041faca476124d27f9e1d8ce9090decbfc166b. PR281 advanced during this review from fb19c2d3 to d156b5d01c8866c525cb170d56b454ce6e18b032; both are tested, with separate raw IDs.

| Record | Actual reviewed evidence | Relation to C1 | Disposition |
|---|---|---|---|
| [PR281](https://github.com/RISE-X-Lab/OpenCollab/pull/281) | Main-to-fb19 focused lifecycle diff; complete four-file fb19-to-d156 diff; real tests on both heads | Adds Session close lock and cleanup diagnostics. No change to the three C1 close implementations in the head advance; latest reproduction remains red | Related active work; reference it, do not claim its fixes absent |
| [PR257](https://github.com/RISE-X-Lab/OpenCollab/pull/257) | Merged metadata and actual Session/snapshot-lifetime diff | Establishes shared native-model references and preserved close-error identity. This is an important compatibility constraint, not the external-waiter recovery fix | Merged, related but not an exact duplicate |
| [PR280](https://github.com/RISE-X-Lab/OpenCollab/pull/280) | Merged metadata and complete 29-file diff | Clears request-admission cancellation context for independent observer requests; does not modify the C1 Session/client/helper close bodies | Merged, different cancellation lifetime |
| Current visible issues | Seven scoped keyword searches plus all visible issue search | #283: startup System messages; #277: candidate Bash boundary; #276: terminal trace; #275: withdrawn body | No exact visible issue found; withdrawn content cannot be inferred |

## Discussion checks

The GitHub connector's discussion/diff calls failed at transport level; their error records are retained and are not mistaken for empty discussions.

Read-only public GitHub REST fallback separately queried each PR's conversation comments, inline comments and review submissions, with pagination handling. All nine successful responses contained zero items, no HTTP error and one page. Therefore no public discussion on this exact contract was observed in those snapshots. This does not rule out deleted, private or internal discussions. PR bodies, tests and implementation comments still express existing design decisions.

## Search scope and limits

Saved search terms: Session.aclose, LLMClient.close, CancelledError, transport close, cleanup cancellation, close_session_resources, resource ownership. PR searches include all states, with at most 100 matches per query; results below that cap are retained in upstream/search-*.json.

No exact duplicate was established. Broad cancellation/ownership work exists in other historical PRs; keyword absence is not proof of novelty. Before actual upstream submission, check main/PR281 again because it is actively changing.

## Recommendation

A narrowly defined Issue remains worthwhile. Keep owned Session cleanup and its native-client chain together; use direct-client retry to explain why changing only the Session flag is insufficient. Do not mix the other audit candidates into it, and do not describe V2 as a completed fix.
