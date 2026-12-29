# Compatibility

What prints in Chromium, in Chromium with the [paged.js](https://pagedjs.org) script, and in zchromium.

| | Version |
|---|---|
| Chromium | Chrome for Testing 159.0.8154.112, "print to PDF" with the CSS page size |
| + paged.js | paged.js 0.4.3 in the same Chrome |
| zchromium | the patch series on 159.0.8154.112 |
| Compared on | 29 December 2026 |

| | Chromium | + paged.js | zchromium |
|---|---|---|---|
| Our feature checks, of 372 | 214 | 273 | 371 |
| web-platform-tests, print, of 429 | 386 | not run | 394 |

**yes**: it prints right. **no**: it does not. **partly**: see the note. **?**: not tested.
Where all three say no, the feature is in a specification only.

zchromium prints paged.js templates with its [stand-in](FEATURES.md#the-script-api-of-pagedjs) for the script. For how each
feature works and its limits, see [FEATURES.md](FEATURES.md).

## Page size and page rules

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `@page` `size`, margins | yes | yes | yes | |
| `size: A6` and the other A sizes from A0 to A10 | partly | partly | yes | Chromium: only A3, A4 and A5. paged.js: the page is A6, but the paper of the PDF is not |
| `size`: envelopes DL, C4, C5, C6 | no | no | yes | |
| Margins of `:first`, `:left`, `:right` and named pages | yes | yes | yes | |
| Landscape page among portrait ones | yes | no | yes | paged.js: one size for the file |
| Named page with its own size | yes | no | yes | |
| `page-orientation` | yes | no | yes | |
| `var()` in `@page` margins | yes | no | yes | |
| `rem` in `@page` margins | partly | yes | yes | Chromium: the font of `@page`, not that of `html` |
| `@page` in `@media print`, `@supports` | yes | yes | yes | |
| `@page` in `@layer` | yes | partly | yes | paged.js: the order of layers is wrong |
| `@page` `width`, `height`, `margin: auto` | yes | ? | yes | |
| `100vw`, `100vh`: the page area | yes | partly | yes | |
| `@media (orientation)`: the paper of the print options | yes | no | yes | as in the specification, `size` in `@page` does not change it |
| Background colour, border, padding on `@page` | yes | yes | yes | |
| Background image on `@page` | partly | yes | yes | Chromium: not always loaded, and in the margins it fails |
| Gradient as the background of `@page` | no | yes | yes | paged.js: placed from the edge of the sheet, not of the margins |
| Root background to the end of the page area | yes | yes | yes | |
| Root background over the margins | no | yes | yes | zchromium: the background of `html`; that of `body` with the stand-in |
| `bleed`, `marks` | no | yes | yes | |
| Positioned box into the bleed, at every edge | no | partly | yes | paged.js: at the bottom only images |
| Document without text gives a page | yes | yes | yes | |
| A wide element does not make all text smaller | no | yes | yes | zchromium: with `html { overflow-x: clip }`, which the stand-in sets |
| `page-margin-safety` | ? | ? | ? | for paper printers |

## Page selectors and names

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `:first`, `:left`, `:right` | yes | yes | yes | |
| `:first:right` | no | no | yes | |
| `:nth(An+B)` | no | yes | yes | |
| `:nth(An+B of name)` | no | no | yes | paged.js: a style sheet with it prints on one page (20 of the failed checks). A blank page counts, but has no name |
| `:blank` | no | yes | yes | |
| `page: name` starts a new page | yes | yes | yes | |
| `@page name:left`, `name:right` | yes | yes | yes | |
| `@page name:first`: first page of the group | no | yes | yes | |
| A list of selectors: `@page a, b:left` | no | no | yes | paged.js: only the last name of the list |

## Margin boxes

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| All 16 boxes, text, `counter(page)`, `counter(pages)` | yes | yes | yes | |
| Font, colour, `text-align`, `vertical-align`, `width` | yes | yes | yes | |
| `max-width` | partly | yes | yes | Chromium: only with a `width` |
| Horizontal text in the left and right boxes | yes | yes | yes | |
| `var()`, also with a fallback | yes | yes | yes | |
| Inherit font and colour from `@page` | yes | yes | yes | |
| Background, border, padding, margin, images | yes | yes | yes | |
| `text-transform`, `letter-spacing`, `text-decoration` | yes | yes | yes | |
| `opacity` | no | yes | yes | |
| `\A` line break, quotes | yes | yes | yes | |
| Counter styles | yes | yes | yes | |
| Counters of the document | no | no | yes | |
| `content: "text" / "alt"` | yes | yes | yes | |
| A web font that only the margin boxes use | no | ? | yes | |

## Running headers

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `string-set: name content()`, `string(name)` | no | yes | yes | |
| `string(name, first)`, `last`, `start` | no | yes | yes | |
| `string(name, first-except)` | no | yes | yes | |
| `string-set` with `content(text)` | no | yes | yes | |
| `string-set` with `attr()` | no | partly | yes | paged.js: not as the second name |
| `string-set` with two names | no | partly | yes | paged.js: the first name only |
| `string-set` with a string, `content(before)`, `content(first-letter)` | no | no | yes | |
| `string-set` with `counter()` | no | no | yes | |
| Text beside `string()` in `content` | no | partly | yes | paged.js: prints the quotes too, or nothing |
| `position: running()`, `element(name)` | no | yes | yes | |
| `element(name, last)` | no | no | yes | |
| Text and `element()` in one box | no | no | yes | |

## Page numbers and references

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `counter(page)`, `counter(pages)` in the text | no | yes | yes | |
| `counter-reset: page` in the document | no | yes | yes | |
| `counter-increment: page` in `@page` | yes | yes | yes | |
| `counter-increment: page` in the document | no | no | yes | |
| `counter-set: page N` in `@page name:first` | yes | ? | yes | starts again at N. `counter-reset` there is for that page only, as in the web-platform-tests |
| `target-counter()`, also with styles and other counters | no | yes | yes | |
| `target-counters()` | no | no | yes | |
| `target-text()`: `content`, `before`, `first-letter` | no | yes | yes | |
| `target-text(…, after)` | no | partly | yes | paged.js: takes the last `::after` rule of the document |
| `leader()` | no | no | yes | zchromium: in a margin box the text is printed once |
| Keyword index with pages, "3-7", "continued on page 9" | no | partly | yes | paged.js: by its page hooks; zchromium: by the `pagelayout` event |

## Page breaks

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `break-before`, `break-after`: `page` | yes | yes | yes | |
| `left`, `right`, `recto`, `verso` | no | yes | yes | |
| `break-after: always` | no | yes | yes | |
| `break-inside: avoid`, also on grid and flex items, `tbody` | yes | yes | yes | |
| `break-inside: avoid-page` | yes | no | yes | |
| `break-before: avoid` | yes | yes | yes | |
| `break-after: avoid` | yes | partly | yes | paged.js: failed in our long report |
| `orphans`, `widows` | yes | yes | yes | |
| Forced break on a grid item, a flex item, a `tr`, in a float | yes | yes | yes | |
| Image higher than a page goes on on the next page | yes | no | yes | |
| Float that does not fit moves to the next page | yes | no | yes | |
| `box-decoration-break: clone` | yes | yes | yes | |
| `position: fixed` on every page | yes | yes | yes | |
| Columns, `break-before: column`, `column-span` | yes | yes | yes | |
| `margin-break` | no | no | no | |
| `float: top`, `float: bottom` | no | no | no | |

## Tables

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `thead` and `tfoot` repeated | yes | no | yes | |
| Rows not split, also with `rowspan` | yes | yes | yes | |
| Caption stays with its table | no | no | yes | |

## Footnotes

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `float: footnote`, calls, markers | no | yes | yes | |
| A long note goes on on the next page | no | yes | yes | |
| Notes in table cells, lists, headings, grid and flex items | no | yes | yes | |
| Note in a repeated table header | no | no | yes | |
| `::footnote-call`, `::footnote-marker`, counter styles | no | yes | yes | |
| `@footnote` border, background, padding, margin | no | yes | yes | |
| `@footnote` `max-height` | no | partly | yes | paged.js: a note much longer than the area lost its text |
| Numbers that start again on each page | no | yes | yes | |
| `counter-reset: footnote N` in the document | no | no | yes | |
| `counter-increment: footnote` on a note | no | no | yes | |
| `footnote-policy: line` | no | yes | yes | |
| `footnote-policy: block` | no | partly | yes | paged.js: failed in one of two documents |
| `footnote-display: inline`, `compact` | no | no | yes | |
| Right-to-left notes | no | partly | yes | paged.js: loses the direction |
| Vertical writing | no | no | yes | |

## The PDF file

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| Text stays text, fonts are embedded | yes | yes | yes | |
| Text with a CSS `filter` that changes colours or opacity stays text | no | no | yes | |
| Text with `blur()` or `drop-shadow()` stays text | no | no | no | it becomes an image; `text-shadow` keeps the text |
| Ligatures read back as letters | yes | yes | yes | |
| Clickable links | yes | yes | yes | |
| Tagged PDF, `alt` text | yes | yes | yes | |
| Bookmarks from the headings | yes | ? | yes | with the print option `generateDocumentOutline` |
| `bookmark-level`, `bookmark-label` | no | no | yes | with the same print option |
| `device-cmyk()` | no | no | no | |
| Hyphenation (`hyphens: auto`) | yes | yes | yes | |
| Vertical writing: page counter and margin boxes | yes | no | yes | |

## Script API of paged.js

| Feature | Chromium | + paged.js | zchromium | Note |
|---|---|---|---|---|
| `Paged.Handler`, `registerHandlers`, `PagedConfig`, `Previewer` | no | yes | yes | zchromium: with the stand-in |
| `beforeParsed`, `filter`, `afterParsed`, `beforePreview` | no | yes | yes | |
| `afterPreview(pages)`, `afterRendered(pages)` | no | yes | partly | `pages` is empty |
| Hooks for each page, `renderNode`, `layoutNode` and others | no | yes | no | left out: use `pagelayout` |

## How this was measured

- Each check prints a document and reads the PDF: text and its place, page sizes, and colours.
- `tests/features` has the 372 checks. `tests/compatibility/pagedjs.py` adds the script of paged.js to them, and moves
  paged media properties from `style` attributes to a style sheet, because paged.js reads only style sheets.
- `tests/compatibility/probe.py` has a small document for each feature that those checks leave open.
- 26 of the failures of paged.js are in `size-names`, which has many sizes in one file. The rows on `size` come from files
  with one size each.
- Where a check failed with paged.js, the text of the page was read before the row said **no**.
- The `@page` `width` row comes from web-platform-tests.
