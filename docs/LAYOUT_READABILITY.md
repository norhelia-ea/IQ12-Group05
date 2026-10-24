# Layout and typography readability

**Current status:** At the user's request, the general enlargement described below
has been reverted. The original compact typography, sidebar widths, content cap,
spacing, controls and chart proportions are restored. The chat readability/source
fixes and Azure credential configuration remain intact. The remaining sections
record the earlier enlargement and its historical validation, not the current UI.

## Root cause

The application used a 13px root font and many explicit 7–11px sizes for body
copy, navigation, buttons, labels and legends. Changing the root alone would not
correct those fixed sizes. Responsive rules shrank several labels further, to
approximately 6px. SVG charts also scaled already small labels down to fit their
containers. There was no application-wide CSS zoom or scale transform.

The main container's 1640px cap limited use of extra-wide windows, though it was
not the cause of small text on ordinary MacBook windows. Narrow columns and
intrinsic chart widths added pressure on tablet and phone layouts. A broad
`.metric-section svg` rule also applied gauge sizing to arrow icons.

## Changes

- Established shared typography tokens: 16px body text, 14px secondary text and
  18px section text, with larger existing editorial headings. Replaced the small
  fixed font sizes throughout desktop and responsive rules. Mathematical
  superscripts, the original logo artwork typography and hidden text on icon-only
  navigation remain special cases. The logo's small single-line tagline is kept
  independent of the application typography scale; its icon cannot shrink in flex layout.
- Removed the main-width cap, retained fluid page padding, and used a 264px
  desktop sidebar. Navigation becomes a 70px rail at tablet widths and a 55px rail
  on phones. The sidebar can scroll on short screens.
- Enlarged primary controls and question selectors to at least 44px in height.
  Filters, toolbars, cards, explanations, notes and action rows wrap or stack
  instead of shrinking their text.
- Rebalanced comparison panels and score cards, removed chart height constraints
  that reduced label size, and sized gauge SVGs separately from arrow icons.
- Kept chart text readable in rendered screen pixels. Dense tables and charts
  have bounded horizontal scroll areas when their labels cannot fit a small
  screen. The page itself does not overflow horizontally. Relationship labels
  wrap on the mobile diagram; scrollable trend and relationship regions support
  keyboard focus.

Existing colors, fonts, visual motifs and application workflows are retained.
Changes are confined to shared frontend styling and chart presentation, browser
tests, documentation and the rebuilt frontend bundle. No backend/statistical/AI
logic, credentials, datasets, conversations or source documents were changed.

## Verification

Headless Chrome checks ran at the default **100% browser zoom**, using CSS-pixel
viewports of 1920×1080, 1470×956, 1280×800, 1024×768, 768×1024, 390×844 and
320×740. Every viewport covered Home, Score Analysis and Engagement Progress,
plus the relationship diagram. Assertions checked:

- 16px computed root/body size and at least 14px visible HTML text, excluding
  mathematical superscripts, logo artwork and intentionally hidden navigation labels.
- At least approximately 14px chart labels after SVG transforms, rather than
  checking only their unscaled font declaration.
- Use of the width available beside the sidebar, normal viewport scale and no
  page-wide horizontal overflow.
- Existing navigation, manager workflows, responsive chat, complete long replies,
  citations and history restoration; no automatic AI-generation requests.

Final results: **12 browser tests passed; 1 skipped**. The skipped existing test
requires real AI output cached in the database; the isolated temporary browser-test
database deliberately has none. No Azure requests were made to populate it.
**39 Python tests passed**, and TypeScript checking plus the Vite production build
passed. Desktop and phone screenshots for all three pages are in
`runtime/screenshots/layout-*.png`; screenshots were also visually reviewed.

The isolated test server was stopped. The user's running server and saved state
were left alone. No dependencies were installed, no Git operations were performed,
and IQ12 Old was not accessed.

## Review locally

The production bundle is rebuilt. Reload the application; if the old appearance
persists, use **Command+Shift+R**. Browser zoom can remain at **100%**. The existing
`./start.sh` command remains unchanged; no environment setup is needed.
