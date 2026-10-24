# Chat readability and sources

Chat could include passage identifiers in the model's answer text even though the
separate source links already used document titles. Replies are now presented with
the corresponding title and page from existing RAG passage metadata. The same
local conversion applies when reading older assistant messages. Unrecognized IDs
display “Reference unavailable”; no source information is invented. User messages
and the original stored assistant text are preserved.

Source links now appear with their individual assistant message. New replies save
their citation metadata in an additional `message_citations` table, created
idempotently alongside the existing tables. No old messages are rewritten or
deleted. Citation metadata for old messages is recoverable from embedded passage
IDs; citations that were never stored and have no embedded ID cannot be recovered.
History display uses local metadata only and never requests embeddings or AI output.

The chat history no longer has a 360px internal scrolling limit. Messages expand
with the page, preserve paragraph breaks, and wrap long unbroken strings. Source
links and the message input also fit narrow layouts. AI prompts, model settings,
Azure authentication, retrieval selection and statistical calculations are unchanged.

Validation:

- 39 offline Python tests passed, including conversion of known/unknown passage
  IDs, legacy database compatibility, retention of original messages, citation
  persistence, local-index unavailability and the chat response integration path.
- TypeScript checking and Vite production build passed.
- Five browser tests passed against an isolated temporary database. New tests at
  1440px and 390px verify multiline replies, long unbroken text, complete layout
  bounds, source title/page links, follow-up replies and history restoration.
- One existing cached-real-output browser test was skipped because the isolated
  database contains no real generations. The check never generates replacement
  output. Existing manager navigation and mobile checks passed.
- No Azure requests, dependency installations, Git operations, or modifications
  to the user's existing conversation history were made during these checks.

Restart the backend with `./start.sh` and reload the browser to load the new
backend presentation logic and rebuilt frontend. The existing credential setup
is retained.
