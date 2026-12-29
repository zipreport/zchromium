# 000: Which engine to build on: WebKitGTK or Chromium

- **Type**: study. It ends in a decision, not in code to ship. Prototype code is thrown away.
- **Planned at**: ZWebKitGTK `f9a486ca` (WebKitGTK 2.54.6), Chromium 156.0.8078.47. 2026-12-26
- **Status**: DONE on 2026-12-27. Chromium was chosen; the report is at the end. Kept as a record: the work on
  ZWebKitGTK has stopped, so the plans for it below no longer apply
- **On hold until it ends**: zwebkitgtk #48, #60, #61. Not on hold: #47 and the other local fixes, which are small
  and tell us nothing about the choice.

## Question

ZWebKitGTK must replace Chromium + paged.js. Is it less total work, over the next years, to add layout to WebKit or
to add paged media features to Chromium?

Three candidates:

| | Base | What we would write |
|---|---|---|
| **W** | ZWebKitGTK, as today | per-page geometry (#48), breaks in grid and flex (#60), columns (#61), and the other tickets of #66 |
| **C** | a Chromium fork | footnotes, `string-set`, running elements, `target-counter()`, `:nth()`, blank pages for `:left`/`:right`, bleed |
| **S** | unpatched Chromium | the same features as C, in a script of our own and passes over the PDF |

## What we know

| | W | C and S |
|---|---|---|
| web-platform-tests for print | 153 of 376 pass | 31 of 376 are listed as expected failures (not run by us) |
| Missing: hard | geometry per page, grid/flex breaks, columns | footnotes |
| Missing: moderate | margin boxes as real boxes, tables, links, tagged PDF | running elements, `target-counter()` |
| PDF/s with 3 clients | 2.78 / 10.82 / 9.80 / 2.08 | 1.79 / 4.61 / 4.66 / 0.96 |
| Peak memory in that run | 677 MiB | 2215 MiB |
| Patch series today | 78 files, 6,452 added lines, 70 files touched | none |
| New major version | twice a year, with bug-fix releases | every 2 weeks; extended stable every 8 weeks, security updates weekly |
| Checkout and build | builds on the workstation with 4 cores | 100 GB of disk, more than 16 GB of memory advised, a rented machine |

The speed row compares two servers, not two engines: `images / invoice / js-chart / table-long`, engine 2.54.5-r6,
older than the current one. zipreport-server also passes `PreferCSSPageSize: false`, so part of what we first saw as
Chromium's page size limits was the server.

Chromium's layout has a builder for page containers, page borders and break tokens
(`third_party/blink/renderer/core/layout/page_container_layout_algorithm.cc`, `paginated_root_layout_algorithm.cc`,
`block_break_token.cc`). Whether footnotes fit into it is **not known**. That is what track C has to find out.

## Method

Each base is tested on **its own hardest missing feature**. The easy features do not decide anything.

### Step 1: Track S, on this machine, no build

1. List the features of C which a script cannot do in unpatched Chromium. A script does not see the pages of a print
   layout, so expect footnotes on this list.
2. Try `target-counter()` and `string-set` in two passes: print, read the page of each target from the PDF, write the
   values into the document, print again.
3. Time both passes on `table-long` and on a document of more than 50 pages.

**Result**: a table of feature, works or not, cost in time. **Stop S** if footnotes need a page layout in script: that
is paged.js again.

### Step 2: Track W, on this machine, 4 cores, low priority

Prototype for #48 in a worktree of zwebkitgtk, on its own branch, never merged:

1. Two widths in one document: a cover with margin 0, then pages with 25 mm. Lines wrap at the width of their page.
2. A landscape page between two portrait pages, with the right page boxes in the PDF.
3. A paragraph and a table that cross from a wide to a narrow page.
4. Run the existing suite. Note which tests break and why.

**Result**: works or not, files and lines changed, the parts of layout that had to change, and what #60 and #61 would
need on top.

### Step 3: Track C, on a rented machine

1. Check out 156.0.8078.47 without history, build `headless_shell`, and record the time of a full build, of a rebuild
   after a change in one layout file, and the disk used.
2. Prototype `string-set` with `string()` in a margin box. This shows what a new property costs.
3. Prototype footnotes, only this much: `float: footnote`, call and marker, the note at the end of the page of its
   call, room kept for it, and a line that moves to the next page when its note does not fit.
4. Move both patches to the next major version. Record conflicts and time. This is the figure that decides the cost of
   the fork.

**Result**: works or not, files and lines changed, build times, cost of one version change.

### Step 4: Same checks on both prototypes

- the feature checks for the prototyped features;
- 50+ page documents: time and peak memory, both engines printing with the CSS page size;
- the web-platform-tests print tests, this time run on Chromium too, with the same script.

Steps 1, 2 and 3 do not depend on each other. Steps 2 and 3 are done by the same rules: no polishing, and the
prototype that fails is reported as failed.

## Decision rule

Fixed now, before any result:

1. **S** if every feature that the ZipReport templates use works, and it is faster than paged.js.
2. **W** if the prototype for #48 passes its four checks without a rewrite of block layout. We keep a small library,
   the speed and memory we measured, and few version changes.
3. **C** if W fails and C's footnotes pass, **and** the version change in step 3.4 is something we can do every 8
   weeks. If not, the security updates stop, and a fork that renders customers' HTML must not run without them.
4. If W and C both fail: stay on ZWebKitGTK, and write down that per-page margins are only for the first page.

When W and C both pass, W wins unless C is clearly less work over all of #66. Work already done is not an argument;
having to do it again is.

## Limits

- Track C has a budget for the rented machine, set by you before it starts. When it is used up, C is reported as
  "not shown".
- Stop a track and report when it needs a change to the feature list in step 3.3, or to the decision rule.
- Nothing is published, released or pushed to zwebkitgtk. No customer documents on the rented machine.

## Open points for you

1. Is an embeddable library (pyzwebkitgtk) a requirement, or only what we have? If it is one, C needs CEF or a process
   of its own, and that should weigh against C.
2. Which paged.js features do the real templates use? The four example reports were the only source so far.
3. Machine and budget for track C.

## Report

All on the benchmark machine (4 CPUs, 7.6 GB of memory, 32 GB of swap added). The prototypes
were not kept in git.

### Track S: unpatched Chromium 156 and extra passes

Method: print; read the page of each heading and note call from the named destinations in the PDF; write page numbers
into the document and print again; lay running headers and notes over the pages from a second PDF.

| Feature | Result |
|---|---|
| `target-counter()` | works, 0 wrong page numbers of 21 |
| running headers (`string-set`) | drawn; checked by eye on 4 pages |
| footnotes in plain text, justified text, notes in `break-inside: avoid` boxes, 40 notes on 7 pages | works: every note present, no text over a note |
| footnotes in a list | failed: line not found. A fault of the prototype, looks fixable |
| footnotes in a table, a grid, two columns | **failed**: a page end is found by one line of text, and here lines stand side by side |
| a note longer than a page | not tested |

| Document | One print | Track S | paged.js |
|---|---|---|---|
| 127 pages, contents and headers, no notes | 0.48 s | 1.21 s, 3 prints | not run |
| 15 pages, 20 notes | 0.11 s | 1.54 s, 13 prints | 0.58 s |
| 127 pages, 180 notes | not measured | stopped after more than 4 minutes, not finished | 3.77 s |

Each page with notes needs its own print, so the time grows with pages x notes. The other times were taken while other
jobs used the machine. Only the difference in size matters.
In the paged.js runs, all 20 and all 180 notes are on the page of their call.

**By rule 1, S is out**: footnotes do not work everywhere, and are slower than paged.js. Without footnotes, S covers
page numbers and running headers in 3 prints. It stays an option if the templates do not use footnotes.

### Track W: per-page geometry in ZWebKitGTK

Not started. Build image copied to the machine.

### Track C: footnotes in Chromium

- Checkout without history: 7 minutes, 30 GB with the tools.
- Full build of `headless_shell`: 4 h 33 min on 4 CPUs and 8 GB of RAM, 39,632 steps, no failures. The output is 5.4 GB
  (component build, no symbols); the checkout with it is 35 GB. A release build with full optimisation was not measured.
- Rebuild after a change in one layout file: 20 s. After a new CSS keyword and property: 86 min (3,696 steps), without
  the build of the file generators before it. ZWebKitGTK: about 3 min for a layout file.
- Prototype: `float: footnote`, `::footnote-call`,
  `::footnote-marker`, `string-set`, `string()`.

How it works: Chromium lays out one page at a time, each with its own size. A page whose notes need room is laid out
again with less height; the least height that holds its notes is found by halving. `FragmentedOofInCb`, an unfinished
Chromium feature that is off by default, must be on.

| Test (A5) | Result |
|---|---|
| nine font sizes, 9 to 24px (#77) | every note on the page of its call, no line cut or printed twice |
| forced break per chapter, after pages with notes (#77) | every heading at the top of its page |
| `break-inside: avoid` boxes (#77) | none cut |
| notes in a list, table, grid, two columns, `position: relative` | all pass. S failed the table, grid and columns |
| 40 notes in 40 short paragraphs | 4 pages, well filled |
| `string-set`, with the value carried to later pages | works, first 7 of 13 pages checked by eye |
| a note longer than a page | **fails**: it prints over the text. Notes are not split yet |

442 pages with 182 notes and running headers: 1.88 s. The same text without them: 1.74 s. One run each.

Shortcuts in the prototype: the two pseudo-elements borrow existing ones, so an unqualified `::footnote-marker` matches
every element; `string-set` only takes `content()` on block boxes; no footnote area styles, no `footnote-policy` or
`footnote-display`; horizontal text only. Chromium's own print tests were not run on it.

Merge of the patch onto Chromium 157.0.8103.81 (three-way, by file): 23 files without conflict, 0 with. 157 was not built, so
compile errors and changed behaviour are not known.

### Decision (2026-12-27)

**Chromium**, by the user, after the result of track C. The rule asked for track W first; W was not built, so this is
not a like-for-like comparison. The next plan is `001-zchromium.md`: a patched `headless_shell` used through rod.

Unmodified rod v0.116.2 starts the prototype and prints four of the test documents with the same results. One document
with a cover without margins, portrait and landscape pages gets the right page sizes without a patch.
