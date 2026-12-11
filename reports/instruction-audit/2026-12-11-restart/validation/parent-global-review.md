# Global audit parent review

The parent read the delivered global JSON and reviewed its normalized properties against the current implementation. `global-reference-review.json` separately records 233 matching source quotes, 238 valid evidence locations, current source identities and the matching read-only config archive identity. Locator validation alone is not semantic proof.

The following implementation groups were read directly after delivery:

- Authentication: Rust token resolution, C++ token override/rejection, gateway constant-time comparison and registration rejection/close branches.
- Accounts: explicit Argon2id parameters, random salt, stored-hash verification, the shared invalid-credentials response, account migrations and startup migration invocation.
- Skill progression: session transition admission, owned-row SQL lock shared with profession changes, expected-level/cap checks, signed role-level formula, exactly-one increment, schema constraints, chain defaults plus saved foreign-profession levels, server response construction, creation/list/selection loading and source protobuf IDs/tags.
- Disconnect/results: Game transient clearing versus retained battle records, result validation and claim before the first await, deduplicated recovery-task scheduling, Town reconnect identity and transient clearing, Game-only entry, entry/re-entry ownership, selective removal, neighbor leave pushes and empty-scene reclamation.
- Gateway/protocol: bind/accept error propagation, clean-shutdown branch, listener supervision, 11/15-byte Rust codec layouts and big-endian encoding. No cross-language byte-equivalence execution is claimed.
- Battle: source guards and finite create/rejoin/cancel codes, WaitingReady cancellation and route erasure, hotbar expansion and authoritative validation, fixed-capacity FIFO/drop-oldest/failed-head retention, service-snapshot/online/offline callbacks, failure exit code and watchdog restart policy, C++20/shared mugen build settings and service constants.
- Editor: Windows CMake launcher generation and template paths. Registry adoption and complete `.box` interoperability remain judgment or unresolved.

These are code-inspection findings about isolated properties at the cited boundaries. Existing test commands in the global audit are guidance and were not run in this restart. Database migrations, live network behavior, whole recovery lifecycles, generated consumers, deployment topology and full Editor/Client builds were not revalidated.

The parent also confirmed the live Chinese database-error responses in `player/progress.rs`, the additional hotbar coverage rejection, and the Editor/converter duration discrepancy. These remain reported findings; no product code was changed. The broader English-output rule, complete-slot requirement and shared-format obligation must not be deleted on the strength of the bounded checkers.

All original guide text remains. `expressed_complete` applies only to the identified atom and its stated boundary; it does not certify a paragraph, every call path or future compliance. Giant historical paragraphs, residual normative text and conflicting requirements retain explicit unresolved coverage. The 225 guide rows and eight additional normative atoms in this lane are distinct from the 121 domain rows.

No additional build, test, generator or experiment was run for this review. The engineering validation remains the single successful unified static/lexer run and its saved receipts.
