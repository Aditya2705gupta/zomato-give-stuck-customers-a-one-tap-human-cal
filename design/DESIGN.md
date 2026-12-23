# Prototype design notes

Redesign of `app/index.html` (21 Dec 2026), following the UI/UX brief and the timetable design chosen on the
redBus prototype. The logic and numbers are unchanged; the shell, layout and the team view's table are new.

## References (shortlist)

- Zomato app support chat, our own teardown in `research/` (screens and reviews): bot bubbles, red reply chips.
- The redBus redesign's references (Page Flows cancel flows: status first, one primary action, money as line
  items) carry over through the shared design system. No new Page Flows research was done for this project.
- IBM Carbon data-table guidelines: toolbar with search and filters above the table, sortable headers, one row height.
- shadcn/ui conventions: neutral tokens plus one accent, 1 px rules instead of shadows, small radius.
- Tableau practice: each chart answers one question; labels sit on the data.

Mobbin and Refero need an account, so they were not used. Nothing is copied; Zomato's colours and logo appear
only inside the phone mock and on the primary button, with the "not affiliated" footer.

## Design system

Restyled on 24 Dec 2026 to the Hub design master (`templates/design`, the same master as the redBus project). It is
built on the core tokens of Astryx, Meta's design system. The earlier design is in git history.

- **Theme:** light by default; dark stays behind the theme switch and is remembered.
- **Stage band:** one dark band at the top, the only dark surface in light mode: the headline, the main number and
  the flowchart in a white card.
- **Type:** Lexend, the font on Zomato's website. Sizes 12 to 42 px, sentence-case labels.
- **Colour:** page `#f1f4f7`, white surfaces, text `#0a1317` and `#445564`. One accent, Zomato's colour
  (`#e23744`). Status colours are Astryx's.
- **Depth:** by stacking. Flat cards get a border, raised content the low or medium shadow, the phone a device shadow.
- **Radius and controls:** radii 8, 12 and 16 px; buttons 36 px tall.
- **Phone:** always light, in Zomato's own app look, unchanged.
- **Layout:** nothing overlaps; no disclaimer footer.

## States covered

- **Loading:** skeleton rows while `sizing.json` loads.
- **Error:** if it fails, a message with a Retry button.
- **Empty:** search or filters with no match show a message and "Clear filters".
- **Success:** "Callback requested", with "Cancel callback" to undo.
- **Dead end today:** "drop us an email" and the chat ends.

## Final check against the references

- **Chat:** bot bubbles left, the customer's replies right in red, and one escalation card with one red button.
- **Team view:** an ops table of last week's chats with search, order-state and issue filters, a "gets the card"
  filter and sortable columns, not tiles. The two charts each answer one question: does fixing it keep the
  customer, and when does the queue fill.
