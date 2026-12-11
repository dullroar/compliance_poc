---
gist: "Read when: fetching or rebuilding from eCFR, FFIEC, FEMA, FCA, govinfo or Federal Register sources, pinning a new regulation text, or a source returns 403/404/406/429/503."
---

# Regulation source access

- 2026-10-08 — eCFR's versioner API needs `Accept-Encoding` compression and a date no later than the title's `up_to_date_as_of` (from `/api/versioner/v1/titles.json`), otherwise it returns 406/404. FFIEC (APOR tables, the Filing Instructions Guide), FEMA and some FCA pages return 403/404 to scripts; the source registry marks those `manual`.
- 2026-12-11 — The eCFR service answered 503 and 429 for long periods during the regulation audit. A fetch tool must keep the sources that it got and let the operator run it again for the rest. A failed fetch does not show that a pin is old.
- 2026-12-11 — A fetch stores the raw bytes of one HTTP GET, and `scripts/check_regime_spec.py` finds a quote in that text. So a pinned source must be the text itself: XML from the eCFR, or HTML from govinfo.gov (the Federal Register, the U.S. Code). A PDF, a page that needs JavaScript and a search page cannot be pinned this way. Guidance that exists only as a PDF (an FCA bookletter, for example) is named with its date and URL in the issue file, and a requirement that rests on it is institution policy (mark P).
- 2026-12-11 — An official interpretation (Supplement I to a part of 12 CFR) is one eCFR appendix of the whole part and is large. Two regimes that need the same supplement each pin it in their own pack.
- 2026-12-11 — Pin a text before the step that needs it. A loop agent has no web access. See [plan-run-lessons.md](./plan-run-lessons.md).
