# 001: zchromium, a Chromium that prints paged media, used through rod

- **Type**: new project. **Status**: IN PROGRESS, step 1
- **Planned at**: Chromium 156.0.8078.47, rod v0.116.2, 2026-12-27
- **Follows from**: the [engine study](000-engine-study.md). The Chromium prototype passed; ZWebKitGTK layout work is paused.

## Goal

A report made for Chromium + paged.js prints the same from plain Chromium, without the polyfill, from a Go program
that already uses rod.

Two products:

1. **zchromium**: `headless_shell` with a patch series for paged media. Same command line, same DevTools protocol.
2. **a Go package for rod**: finds or downloads zchromium, starts it, prints. rod itself is not changed or forked.

**Scope, set by the user on 2026-12-27**: every function of paged.js and every function of ZWebKitGTK. `FEATURES.md` is
the list, and the project is finished when each row says **done**.

## What is known

Measured in the engine study with the prototype, on 4 CPUs and 8 GB:

| | |
|---|---|
| Unmodified rod v0.116.2 | starts the prototype and prints. Footnotes, running headers, 442 pages: right |
| Page sizes, margins and orientation per page | work in Chromium without a patch |
| Footnotes in text, lists, tables, grids, columns | work in the prototype |
| A note longer than a page | fails, prints over the text |
| Speed | 442 pages with 182 notes: 1.0 s through rod, browser already running |
| Full build / one layout file / a new CSS property | 4 h 33 min / 20 s / 86 min |
| Patch moved from 156 to 157 | 23 files, no merge conflicts. 157 not built |

## Decisions

1. **Patch series, not a copy of the Chromium repository.** One repository with a pinned Chromium tag, numbered
   patches, build scripts and tests, as ZWebKitGTK does. The checkout is about 30 GB and stays on the build machine.
2. **No change to the DevTools protocol.** All features are CSS. Any driver works: rod, chromedp, Puppeteer.
3. **One runtime feature, `ZPagedMedia`, on by default in our build.** Off, pages print as in upstream. It also turns
   on `FragmentedOofInCb`, the unfinished Chromium feature that footnotes need.
4. **New code in new files where possible**, with small hooks in Chromium's files. This keeps version changes cheap.
5. **CSS names follow the specifications**, and behave as in paged.js where the specification is open.

## Go package

```go
l, err := zchromium.NewLauncher(ctx)  // *launcher.Launcher with Bin set; every rod option still works
b := rod.New().ControlURL(l.MustLaunch())
r, err := zchromium.PDF(page, opts)   // waits for fonts and images, uses the CSS page size, prints
```

- Download by version with a SHA-256 in the source, into rod's cache folder; or `ZCHROMIUM_BIN`.
- `Supported(page)` asks `CSS.supports("float", "footnote")`, so a program can fall back to paged.js.
- zipreport-server can use it by changing the browser path. It needs no new code for that.

## Steps

Each step ends with its tests passing.

1. **Repository and build.** Pinned tag, patches applied by script, build in a container, release settings.
   Measure: build time, size of the package, start time. *Done when* a clean machine builds a package that rod starts.
   *Done, 28 December 2026*, with link-time optimisation, control-flow integrity and profile-guided optimisation off.
   The last 27,728 of about 40,000 steps took 4 hours with 4 processors and 8 GB. The package is 70 MB, 221 MB
   unpacked. Start and print of a one-line page: 145 ms, the full Chrome 156 takes 511 ms. All suites give the same results
   with the package as with the test build. Not done: a build on a clean machine from start to end.
2. **Safety net.** Chromium's own print tests on an unpatched build and on ours; the paged media tests of
   web-platform-tests; the 113 paged.js documents; the ZWebKitGTK tests that check pages and not internals.
   *Done when* a list of known failures is recorded and every later step is compared with it.
   *Result, 27 December 2026* (`scripts/test.sh`, baselines in `tests/baseline`):

   | Suite | Chrome 156 | with `FragmentedOofInCb` | prototype |
   |---|---|---|---|
   | web-platform-tests, print | 346 of 413 | 338 | 338 |
   | Blink `printing/` with a reference | 49 of 75 | 40 | 40 |
   | Our feature checks | 174 of 280 (corrected) | not run | not measured again |
   | paged.js documents, same number of pages | 85 of 114 | not run | 88 |

   Our code lost no test. Turning on `FragmentedOofInCb`, which our footnotes use, lost 17: fixed boxes, and boxes
   positioned in a clipped container, which gave 53 pages in place of 2. Step 3 removed it: our build
   now has the results of Chrome 156 in the first two rows.

   *Correction, 28 December 2026.* The colour check looked at the page before the right one, from page 2 on. For Chrome,
   11 of the 280 checks failed and 1 passed by mistake: 174 pass, not 164. The baselines here are measured again.
   `revoked-blob-print.html` passes in some runs only, with unpatched Chrome too, and is marked so in them.

   Not done: Blink's tests that compare a text dump, which need Chromium's own test program; the ZWebKitGTK tests.
3. **Footnotes, for real.** Own pseudo-elements; notes split over pages; footnote area style; notes in repeated table
   headers; right-to-left and vertical text; without the 17 tests that `FragmentedOofInCb` loses: use it for documents
   with footnotes only, or repair it, or do without it.
   *Done when* the prototype's tests and a note of three pages pass.
   *Done, 27 December 2026:* the layout part. Notes split over pages, notes in positioned boxes, no
   `FragmentedOofInCb`, no text lost in 92 documents.
   *Done, 28 December 2026:* the CSS and the styles of the area. All footnote checks pass: 217 of 289 feature checks in
   total, 176 with Chrome 156; web-platform-tests and Blink tests as with Chrome 156; no text lost in 105 documents.
   Left: `@footnote` styles in vertical text are not tested.

   *Design.* Three parts, so that only the second one costs a long build:
   - **Layout.** Notes go up to the page area in a list of their own (`PhysicalFragment::PropagatedData`, as sticky boxes
     do), not with the positioned boxes. No `FragmentedOofInCb`. A note that does not fit goes on on the next page, by
     its break token; pages without text are added at the end when needed.
   - **CSS, all in one build.** `::footnote-call` and `::footnote-marker` get their own selector types, which match
     footnotes only, but keep the slots of `::interest-button` and `::before`: own slots would touch about 40 places
     each. So `::before` of a note and its `::footnote-marker` are one box. Default content and the `footnote` counter
     are set by the style resolver, not by the browser's style sheet, where the rule would apply to every element.
     `footnote-policy`; `@footnote` inside `@page`, handled as the margin boxes are; `counter-reset: footnote` in `@page`.
   - **Layout with those styles.** Border, padding, margin and `max-height` of the area; `line` and `block` policy; notes in
     repeated table headers; vertical pages.
4. **Running headers.** `string-set` with text, `attr()`, `content()` and more than one name; `string()` with `first`,
   `start`, `last`, `first-except`; inline elements; `position: running()` and `element()`, also with text beside it.
   *Done when* the running header checks in `tests/features` (`css-running-content`, `css-paged` 16 and 17, `gap-ms` 16,
   `rv-strs`) pass, and an element of 20 pages of header use prints on each of them.

   *Design.*
   - **One long build for steps 4 to 6.** A new property or selector costs about an hour of build, however many there are.
     So the syntax of all three steps goes in together: `string-set`, `string()`, `element()`, `position: running()`,
     `target-counter()`, `target-text()`, `:nth()`, `:blank`. Until its step is done, each new function prints nothing.
     After that, layout work compiles in about a minute.
   - **One new `ContentData` type** holds `string()`, `element()` and `target-*()`, with their names and keywords. It
     replaces the prototype's counter with a name that starts with `string:`.
   - **`string-set`** keeps, for each name, a list of parts: text, `attr()`, `content(text | before | after |
     first-letter)`, `counter()`. The text is made when the pages are read. Elements inside a line count too; the prototype
     sees blocks only.
   - **Four values per name and page**, for `first`, `start`, `last`, `first-except`. The same table serves running elements.
   - **`position: running(name)`** takes the element out of the text the way footnotes are taken out: a fixed box, in a
     list of its own that goes up to the page. It keeps the styles of its place in the document.
   - **`element(name)`** puts that box inside the margin box, on each page that shows it, as notes in repeated table
     headers are: `LayoutRepeatableRoot`. It paints in the place of the page container, not of the page area.

   *Done, 28 December 2026.* 241 of 289 feature checks pass, 176 with Chrome 156; no web-platform-test or Blink test
   is lost. `tests/running` has 11 documents, with a header on 50 pages. The syntax of steps 5 and 6 is in the
   same build; `:nth()` works already.
   The risk below did not come true: the element is laid out once for each width, and each page gets a copy of the
   layout with its width.

   *Main risk, tried first.* Repeated copies share the layout of the first one. A header used on portrait and landscape
   pages needs two widths. Try a second layout for each width. If Chromium cannot do that, scale the first one, which
   the feature list allows, and compare with paged.js.
5. **Page numbers in the text.** `counter(page)` in the document, `counter-reset: page`, `target-counter()`,
   `target-text()`, the list of element ids with their pages, and the page callback for dynamic indexes. These need more than one layout pass; Chromium has a
   second pass for the total page count. *Done when* a contents list and a keyword index of a document of more than
   100 pages have the right numbers.

   *Done, 28 December 2026.* 262 of 289 feature checks pass; no web-platform-test or Blink test is lost.
   `tests/references` has 8 documents: contents and an index at the end and at the start of 140 pages, ranges, totals
   per page, `counter-reset: page`. They print in about 1.5 s. The page callback is the event `pagelayout`, described
   in `FEATURES.md`. After each layout the numbers are set in the text, and the document is laid out again until
   they stay the same, at most 5 times.
6. **Page selectors and breaks.** `:nth()`, `:blank`, `name:first`; `left`, `right`, `recto`, `verso`;
   `break-after: always`; captions that stay with their table; `bleed` and `marks`; root background over the margins;
   the last margin box differences.

   *Done, 28 December 2026.* 279 of 289 feature checks pass; no web-platform-test or Blink test is lost.
   `tests/pages` has 15 documents: blank pages in up to 119 pages, page groups, captions, bleed and marks. Margin box
   widths were right in Chromium already. `:nth(An+B of name)` was left out then, and came with #2.
7. **Stand-in for `paged.js`.** The script API that `FEATURES.md` lists, so existing templates print unchanged.

   *Done, 28 December 2026.* 280 of 289 feature checks pass; no web-platform-test or Blink test is lost. Of the 114
   examples of paged.js, 108 have as many pages as in paged.js (87 without the stand-in). The ZipReport templates print
   the same, but for the margin of a rule that is not valid CSS. They showed three faults that are corrected: an empty
   last page after notes with a line above them, missing images of named pages, and page images of the wrong size.
8. **Go package**, with the example reports printed both ways: paged.js and zchromium.
   *Result, 28 December 2026*: 6 of the 7 reports have the same words on every page. The seventh has 6 pages and not 7,
   because its style sheet has a `@page :left` inside another rule, which is not valid CSS. In the same step: `leader()`,
   `counter()` in `string-set`, `string(name, start)`, `counter-increment: page` in the document,
   `html { overflow-x: clip }`, fonts of margin boxes, and letter widths as in Chrome.

   | Suite | Chrome 156 | zchromium |
   |---|---|---|
   | web-platform-tests, print (edges may be a pixel off) | 370 of 413 | 379 |
   | Our feature checks | 181 of 290 | 289 |

   Time to a PDF, middle of three runs, on 4 processors, build without ThinLTO and PGO:

   | Document | Chrome with paged.js | zchromium, stand-in | zchromium, CSS only |
   |---|---|---|---|
   | Book, 106 pages | 2.8 s | 1.0 s | 0.7 s |
   | Book, 324 pages | 8.8 s | 2.6 s | 2.1 s |
   | Text, 359 pages | 8.9 s | 3.1 s | 2.2 s |
   | Table, 98 pages | 3.6 s | 3.0 s | 2.1 s |
9. **Move to a new version and build it.** This gives the real cost of a version change, before anything is released.

   *Done, 29 December 2026*, to 159.0.8154.112, the stable version (156 was three versions old). Of 79 changed files, 73
   merged by themselves, 6 had small conflicts. Two files needed changes for a new parameter of `BlockNode::Layout()`. One
   fault showed only in the tests: `OutOfFlowLayoutPart::Run()` now returns early for a page without positioned boxes, and
   no footnote was printed. No test that passed on 156 is lost: 394 of 429 web-platform-tests (Chrome 159: 386), 50 of 75
   Blink tests (50), 328 of 329 feature checks (198). The full build took almost four hours with 4 processors.

Step 8 can start after step 1. The order of 3 to 6 follows the ZipReport templates, if they show another need. Rows marked
**in Chromium** in `FEATURES.md` get their tests in step 2.

## Security updates

The browser renders customers' HTML, so an old Chromium is not acceptable.

- Follow the stable channel: each security release is a new tag, patches applied, tests, build. A new major version
  about every four to eight weeks.
- A script checks for new tags and tries the patches, so a conflict is known the same day.
- **Stop rule**: when we cannot keep up with security releases, the project ends and reports go back to Chromium +
  paged.js. `Supported()` keeps that way open.

## Risks

| Risk | What we do |
|---|---|
| `FragmentedOofInCb` is unfinished; upstream may change or drop it | step 2 tests it alone; step 3 decides if we carry it |
| 4.5 hours per full build on a small machine | step 1 measures a larger one and a compiler cache |
| Release settings can need more than 8 GB to link | measured in step 1 |
| Patents and codecs | build without proprietary codecs |
| The name: "Chromium" and its logo belong to Google | ask before a public release |

## Not in this plan

A Go library that runs Chromium in the same process; Windows, macOS and ARM; the paged.js hooks that run while pages are made
(dynamic indexes are done without them, see `FEATURES.md`); pyzwebkitgtk
and ZWebKitGTK, which stay as they are.

## Questions

1. Which machine builds it? The present one is a throwaway.
2. Linux x86-64 only for now?
