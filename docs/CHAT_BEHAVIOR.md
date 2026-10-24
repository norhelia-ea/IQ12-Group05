# Conversational chat — October 24, 2026

## Cause and completed changes

Chat previously shared the detection-explanation system prompt, retrieved the
same finding-based passages for every message, and serialized the conversation
inside one JSON input. This favored repeated analytical summaries over the
manager's latest intent. The textarea had no Enter submission handler.

The resumed implementation retains the changes already made and completes them:

- Chat has dedicated conversational instructions layered on the existing
  statistical and safety boundaries. It answers the latest message, uses brief
  greetings and concise replies by default, and expands when detail is requested.
  Detection Details and Suggested Questions keep their existing generation prompt.
- Selected team name/ID, year, question and detection remain available as background
  data. The backend validates the question against the authorized detection and
  determines the team name from its own dataset metadata.
- The most recent 20 saved messages are sent in order as user/assistant turns,
  followed by the latest user message. Full saved history remains intact in SQLite.
  This follows the [official Responses API conversation-state guidance](https://developers.openai.com/api/docs/guides/conversation-state).
- Retrieval considers the latest message and recent user questions as well as the
  selected finding. Pure courtesy messages skip retrieval, but their replies still
  come from the real GWU model. There are no canned production responses. Mixed
  greeting-plus-question messages still retrieve evidence normally.
- Replies may return no citations when no research is needed. Research citations
  remain restricted to retrieved passages and display document titles/pages.
  Chat output now uses the existing Pydantic schema for local validation too.
- Enter sends; Shift+Enter inserts a newline. IME composition and held Enter do not
  trigger premature or repeated sends. A draft typed while waiting is preserved.
- A reply or error from a pending request is ignored in the UI if the manager has
  since changed team, year, question or detection. The original thread remains the
  backend persistence scope.

The existing `gw-sb-05` endpoint, credential resolver, `gpt-5-mini` deployment,
API version, minimal reasoning, 3000-token chat budget and disabled SDK retries
are unchanged. No statistical thresholds, calculation rules, datasets, RAG source
files, embeddings index or personal Codex configuration were changed. The compact
visual design is retained, with a keyboard hint added beneath the input.

## Verification

- **51 offline Python tests passed.** New coverage includes greeting retrieval
  bypass, the provider request path, empty-citation schema, mixed-intent messages,
  current-message retrieval, role ordering, follow-ups, team isolation, bounded
  context without history deletion, invalid citations, and selected-question API
  validation. Existing statistical, dataset, access and citation tests still pass.
- **14 browser tests passed; 1 skipped.** Enter/Shift+Enter, IME composition,
  duplicate submission, preservation of a new draft and stale-team replies are
  covered, alongside long-message wrapping, citation/history display, manager
  workflows and the compact layout at seven viewport sizes. Browser tests use
  fixtures for AI replies and an isolated temporary database. The skipped check
  requires an existing real-generation cache; no request was made to populate it.
- TypeScript checking and the Vite production build passed.

Real `gpt-5-mini` verification used a temporary three-turn conversation with the
existing knowledge index:

| Case | Result |
| --- | --- |
| `hi` | Brief greeting, 13 words, no numeric finding, no citations |
| Q00 score/benchmark question and conversation advice | 95 words; both means match supplied facts; 2 document citations |
| Follow-up asking for one opening question | 23 words; one question; scores not repeated; all 6 messages saved in the temporary thread |

The final flow made five counted provider requests: three Responses generations
and two query embeddings, all HTTP 200, with no automatic retry or rate limit.
Two additional preliminary greeting requests occurred while fixing the verifier:
the installed SDK uses its exported `DefaultHttpxClient` rather than the separate
`httpx.Client` class, and the original numeric-content assertion incorrectly treated
the assistant name `IQ12` as statistical content. A separate initial import-path
failure made no requests. These were verification-harness issues; no production
response was replaced by a mock or a hardcoded greeting.

Safe final metadata is recorded in `runtime/chat-behavior-verification.json`.
The opt-in script `scripts/verify_chat_behavior.py --run` repeats the live test
with a five-request cap per run; it must not be invoked as an ordinary offline
test. It never prints credentials or complete provider response bodies.

No user conversation history was changed by testing. The temporary browser server
was stopped, and no Git operations or access to IQ12 Old occurred.

## Local review

Restart the existing backend with `./start.sh`, then reload the browser (use
Command+Shift+R if needed). Try a greeting, ask about the selected finding, then
ask a short follow-up. Enter submits and Shift+Enter inserts a new line.

Conciseness and intent handling are model instructions, not fixed templates; the
live cases verify representative behavior rather than guaranteeing every wording.
