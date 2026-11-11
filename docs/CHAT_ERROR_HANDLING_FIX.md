# Chat error handling and context recovery

## Cause

Chat previously sent the displayed AI snapshot identifier without checking whether its immutable snapshot still existed. After a local database reset or a stale browser session, the generation cache could outlive that snapshot. A chat request could then fail even though the selected statistical finding was valid. Errors were also shown away from the conversation controls, and the draft could be lost or difficult to retry.

## Changes

- The cached-details endpoint now returns a saved result as current only when its snapshot exists for the same team, year, and finding. An older compatible output may still be shown as previous content, without pretending that it is a restorable snapshot.
- A missing historical snapshot opens the latest snapshot for the same finding when available, with an explicit notice. It never substitutes a snapshot from another finding.
- Chat validates the selected question against the current finding. If a snapshot is stale, it uses the latest snapshot for that finding or the current statistical finding, and returns a context notice. This does not change detection calculations or saved history.
- The frontend places a readable error or context notice beside Chat. It retains the manager's draft on failure, offers Retry when appropriate, and distinguishes expired sessions, temporary AI contention, unavailable AI, network errors, and stale findings.
- Temporary `ai_busy` contention receives one delayed retry while the same team, year and finding remain selected. A second failure stops and offers a manual retry. No automatic retry is made for a different error category.
- The manager profile selector can be focused from an expired-session message. Chat does not start while Detection Details is loading or generating.

## Manager-facing messages

All chat errors appear between Suggested Questions and Chat, with Retry only when a retry is useful. The original draft stays in the input.

| Condition | Message or behavior |
| --- | --- |
| Details still generating | Send and suggestion chips are disabled; “IQ12 is preparing this finding's details…” is shown. |
| AI request busy | One delayed retry for the same finding; then “IQ12 is busy finishing another request. Try again in a moment.” |
| Invalid selected question | Backend uses the first question in the current finding. |
| Provider or validation failure | “IQ12 couldn't produce a reliable answer this time. Your message is still in the box, try again.” |
| Session expired | “Your session ended. Select your manager profile again to continue.” A profile-picker action is shown. |
| Finding no longer displayed | “This finding is no longer shown for the selected team and year. Choose another pattern.” |
| Network or gateway failure | “IQ12 couldn't reach the server. Check your connection and try again.” |
| Empty message | No request and no error. |
| Missing backend credential | “The AI assistant isn't available right now. Statistics and saved notes still work.” |
| Selection changes | The old chat error is cleared; late responses for the prior finding are ignored. |

## Verification

Focused backend tests cover a cache entry without its snapshot, missing historical snapshots with and without a same-finding fallback, stale chat snapshots, and a selected question outside the current finding. Browser tests cover message preservation and the visible error actions for session, contention, network, AI, and stale-context cases. All browser tests use a disposable SQLite database and disable live AI.

On November 11, 2026, the full Python suite passed **340 tests**, the frontend
build passed, and the affected Playwright regression set passed **44 tests** on
an isolated V2 test server. The chat-specific set passed **10 tests**. These
checks verify local behavior and error presentation. A hosted Render restart
and a real GWU outage have not been simulated; provider availability should be
checked separately during hosted acceptance.
