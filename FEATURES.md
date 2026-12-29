# Features zchromium must have

The rule: **everything paged.js 0.4.3 does, and what reports need beyond it.** A template made for paged.js prints the
same in zchromium, without the polyfill.

Taken from a comparison of Chromium 156 and paged.js of 26 December 2026, and from the source of paged.js.
[COMPATIBILITY.md](COMPATIBILITY.md) compares the results in Chromium, paged.js and zchromium.

- **in Chromium**: our check passed on unpatched Chromium. It needs a test here, no code.
- **prototype**: works, with limits. Not finished.
- **to do**: has to be written.
- **done**: written, and a test here checks the PDF.

117 features: 57 in Chromium, 60 done, 0 to do, 0 prototype. Rows from **own** are what we need
beyond paged.js, and rows from **CSS** are in the specification and not in paged.js.

A state changes to **done** only when a test in this repository prints it and checks the PDF.

### Page size and page rules

| Feature | From | State |
|---|---|---|
| `@page` `size`: named sizes, two lengths, `landscape` | paged.js | in Chromium |
| `size`: A0 to A2, A6 to A10, and the envelopes DL, C4, C5 and C6 | paged.js | done |
| `@page` margins, one set for the document | paged.js | in Chromium |
| Sizes in the PDF are the CSS sizes | paged.js | in Chromium |
| Margins of `:first`, `:left`, `:right` and named pages | paged.js | in Chromium |
| `rem` in `@page` margins | paged.js | done |
| `@page` in `@media print` and `@supports` | paged.js | in Chromium |
| `@page` in `@layer` | paged.js | in Chromium |
| `@page` `width`, `height`, `margin: auto` | check paged.js first | in Chromium |
| `100vw`, `100vh`: the page area | paged.js | in Chromium |
| Background colour, border and padding on `@page` | paged.js | in Chromium |
| Background image on `@page`, also of a named page | paged.js | done |
| Root background to the end of the page area | paged.js | in Chromium |
| Root background over the margins | paged.js | done |
| `bleed`, `marks` | paged.js | done |
| Gradients as the background of `@page` | paged.js | done |
| Document without content gives a page | paged.js | in Chromium |

- Chromium loads only the images of a first page without a name, and sizes them by the length of the document. Here
  each page gets its images. `background-size: cover` fills the sheet; an image of another size starts at the inside of
  the margins, and in paged.js at the edge of the sheet.
- `bleed` makes the sheet larger on each side, and `marks` are drawn in it. `marks` without a `bleed` gives 6pt, as in
  the specification; paged.js gives 6 mm.
- With `bleed`, content can go past the page area to the edge of the sheet, so a wide element no longer makes the
  document print smaller. What a page prints outside its own sheet does not show on another page, except the rest of
  something that cannot be split, such as an image higher than the page.
- Past the top and the bottom, only a positioned box can go into the bleed, and only when all of it ends there:
  `position: absolute; inset: -3mm`, or the margin and the bleed together on a page with margins. Everything else goes on on the next page, as without a bleed. Else an image that
  ends just past the page would lose its last millimetres to the knife. Lines of text never go past the bottom.
- Without a `bleed`, Chromium makes the whole document smaller when something is wider than the page.
  `html { overflow-x: clip }` turns that off: the text keeps its size and what is too wide is cut. The stand-in for
  paged.js sets it.
- Each page name starts a new page, also on flex items, in positioned boxes and on boxes without a height, as in
  Chromium and paged.js. Five web-platform-tests ask for one page there.
- Letters have the width that the font says, as in Chrome. An unpatched `headless_shell` makes small text of web fonts
  up to 8% wider, which gives other line breaks.
- Only the background colour of `html` goes over the margins. One on `body` stays in the page area, as the
  web-platform-tests ask.

### Page selectors and names

| Feature | From | State |
|---|---|---|
| `:first`, `:left`, `:right` for margin boxes | paged.js | in Chromium |
| `:nth(An+B)` | paged.js | done |
| `:nth(An+B of name)`: the place in its group of pages, as for `name:first` | CSS | done |
| `:blank` | paged.js | done |
| `page: name` starts a new page | paged.js | in Chromium |
| `@page name:left`, `name:right` | paged.js | in Chromium |
| `@page name:first`: first page of the group | paged.js | done |
| A list of selectors: `@page a, b:left` | CSS | done |
| `@page` cascade: a rule only overrides what it declares | own | in Chromium |

### Margin boxes

| Feature | From | State |
|---|---|---|
| All 16 boxes, text, `counter(page)`, `counter(pages)` | paged.js | in Chromium |
| Font, colour, `text-align`, `vertical-align`, `width` | paged.js | in Chromium |
| Horizontal text in the left and right boxes | paged.js | in Chromium |
| `var()` from `:root` | paged.js | in Chromium |
| Inherit font and colour from `@page` | paged.js | in Chromium |
| A web font that only the margin boxes use is loaded | paged.js | done |
| Background, border, padding, margin, `url()` images | paged.js | in Chromium |
| `text-transform`, `letter-spacing`, `text-decoration` | paged.js | in Chromium |
| `opacity` | paged.js | done |
| Width shared as in the specification | paged.js | in Chromium |
| `\A` line break, quotes | paged.js | in Chromium |
| Counter styles | paged.js | in Chromium |
| `content: "text" / "alt"` | own | in Chromium |
| `var(--x, fallback)` in `content` | own | in Chromium |
| `min-width`, `max-width`, `min-height`, `max-height`, in a box with a `width` or `height` | own | in Chromium |
| The same, in a box without: the other boxes get the space that is left | paged.js | done |
| Long text wraps inside the box | own | in Chromium |

### Running headers

| Feature | From | State |
|---|---|---|
| `string-set: name content()`, `string(name)` | paged.js | done |
| `string(name, first/last)` | paged.js | done |
| `string(name, start)` | paged.js | done |
| `string(name, first-except)` | paged.js | done |
| `string-set` with `attr()` | paged.js | done |
| `string-set` with `counter()` and `counters()`, also of `page` and `pages` | CSS | done |
| `string-set` with `content(text)`, or with two names | paged.js | done |
| Text after `string()` in `content` | paged.js | done |
| `position: running()`, `element(name)` | paged.js | done |
| Text and `element()` in one box | own | done |
| Running elements keep images, gradients, borders and nested blocks | paged.js | done |
| A running element wider than its box is laid out again at the width of the box, or scaled | own | done |

A running element alone in its margin box is as wide as the box; a line of plain text follows the `text-align` of the
box. It inherits from its place in the document. In paged.js it inherits from the margin box.
`string(name, start)` is the value of the page before, or that of the element when it is the first thing on the page.

### Page counter and cross-references

| Feature | From | State |
|---|---|---|
| `counter-reset: page` in the document | paged.js | done |
| `counter-increment: page` in `@page` | paged.js | in Chromium |
| `counter-increment: page` in the document | CSS | done |
| `counter(page)` in the text | paged.js | done |
| `target-counter(attr(href), page)` | paged.js | done |
| `target-counter()` with counter styles, other counters or attributes | paged.js | done |
| `target-text()`: `content`, `before`, `first-letter` | paged.js | done |
| `target-text(…, after)` | paged.js | done |
| `leader()`: `dotted`, `solid`, `space`, or a string | CSS | done |

`.toc a::after { content: leader(dotted) target-counter(attr(href), page) }` fills the line up to the page number. Several
leaders on a line share the space, and a float beside the line makes it shorter. Limit: a leader in a margin box prints
its text once.

`@page name:first { counter-set: page 1 }` starts the numbers again. `counter-reset` in `@page` is for that page only:
the page after it goes on as if it were not there, as the web-platform-tests ask.

### Page breaks

| Feature | From | State |
|---|---|---|
| `break-before`, `break-after`: `page`; `page-break-*` | paged.js | in Chromium |
| Page break on the first or last section adds no empty page | paged.js | in Chromium |
| `left`, `right`, `recto`, `verso` | paged.js | done |
| `break-inside: avoid` on blocks, tables, floats | paged.js | in Chromium |
| `break-inside: avoid` on grid items and column flex items | paged.js | in Chromium |
| `break-inside: avoid` on a `tbody` | paged.js | in Chromium |
| `break-before: avoid` | paged.js | in Chromium |
| `break-after: avoid` | paged.js | in Chromium |
| `orphans`, `widows` | paged.js | in Chromium |
| Forced break on a grid item, a flex item or a `tr` | paged.js | in Chromium |
| `break-after: always` | paged.js | done |
| `break-inside: avoid-page` | own | in Chromium |
| Forced break in a float or a positioned box, or in a block in an inline | paged.js | in Chromium |
| `margin-top` kept after a forced break | paged.js | in Chromium |
| Image higher than a page goes on on the next page | own | in Chromium |
| Float that does not fit moves to the next page | own | in Chromium |
| `box-decoration-break: clone` | paged.js | in Chromium |
| `position: fixed` on every page | paged.js | in Chromium |
| Multi-column content in columns | paged.js | in Chromium |
| `break-before: column` | paged.js | in Chromium |

### Tables

| Feature | From | State |
|---|---|---|
| `thead` repeated | own | in Chromium |
| Rows not split | paged.js | in Chromium |
| Caption stays with its table | own | done |

### Footnotes

| Feature | From | State |
|---|---|---|
| `float: footnote`, calls and markers, notes on the page of their call | paged.js | done |
| Pages after footnotes follow the layout | paged.js | in Chromium |
| A long note goes on on the next page | paged.js | done |
| Footnotes in table cells, lists, headings, grid and flex items | paged.js | done |
| `@footnote` border, `::footnote-call` style, call with a counter style | paged.js | done |
| Numbers that start again on each page (`@page { counter-reset: footnote }`) | paged.js | done |
| `counter-reset: footnote N` in the document | own | done |
| `footnote-policy: auto`, `line`, `block` | paged.js | done |
| `footnote-display: inline`, `compact`: short notes share a line | paged.js | done |
| Border, background, padding, margin and `max-height` of `@footnote` | paged.js | done |
| A note in a repeated table header or footer is on each page of the table | paged.js | done |
| Bold, images and insets in notes | paged.js | done |
| Right-to-left and mixed text in notes | own | done |
| Continued notes keep their style; no limit on the number of parts | own | done |
| A note never prints over a margin box, and no text of it is lost | own | done |

Limits: with `footnote-display: inline` a note that does not fit in the rest of the line starts on a new one, and does
not flow through it. A note in a repeated table header is not split. The style of `@footnote` is not tested in vertical
text.

### The PDF file

| Feature | From | State |
|---|---|---|
| Text stays text, fonts are embedded | paged.js | in Chromium |
| Text with a CSS `filter` that changes colours or opacity stays text. `blur()` and `drop-shadow()` make an image | own | done |
| `html { overflow-x: clip }`: a wide element does not make the document smaller | paged.js | done |
| Ligatures read back as the letters of the document | paged.js | in Chromium |
| Clickable links | paged.js | in Chromium |
| Tagged PDF | paged.js | in Chromium |
| `alt` text of a missing image | paged.js | in Chromium |
| Vertical writing: margin boxes and page counter | own | in Chromium |
| Vertical writing: footnotes | own | done |
| List of element ids with their page numbers, for the calling program | own | done |
| `bookmark-level`: `auto`, `none` or a number, on any element; `bookmark-label`: strings, `content()`, `attr()`, counters. Needs the print option `generateDocumentOutline` | CSS | done |

Filters are applied to each colour. Where one goes past the range of a colour, as `contrast(2)` or `saturate(3)` do,
half-transparent parts look a little different from the screen.

## Resolution

A PDF has no blur, so blurred things are put in it as images, with 300 dots per inch. The switch `--pdf-raster-dpi=N` of
the browser sets another resolution:

```sh
headless_shell --pdf-raster-dpi=150 --print-to-pdf=out.pdf file:///path/page.html
```

From Go, `l.Set("pdf-raster-dpi", "150")` on the launcher, before the launch.

| Follows the switch | Does not |
|---|---|
| `filter: blur()` and `drop-shadow()`, with the text in the element | Text, borders, SVG, gradients, masks: they stay vectors |
| `box-shadow` and `text-shadow` with a blur | Shadows without a blur: they stay vectors |
| Emoji in an element with a `filter` | Emoji elsewhere |
| | Pictures and `canvas`: they keep their own pixels, also with a colour filter |

- The lowest value is 72 and the highest 1200. A value outside is moved to the nearest of the two; one that is not a whole
  number is ignored, and 300 holds.
- It holds for the whole browser. There is no print option and no CSS for it, so two resolutions need two browsers.
- Choose 150 for the screen and for small files, 300 for print, and 600 for blurred text that must stay fine. One page
  full of filters had 103 KB at 72, 147 KB at 150, 266 KB at 300, 575 KB at 600 and 1.6 MB at 1200.
- For a sharper `canvas`, give it more pixels: `canvas.width` larger than its width in CSS.

## Dynamic indexes

What templates use the page hooks of paged.js for. Here it needs no hooks: a script in the template builds the list
before printing, and the page numbers come from the layout.

| Feature | How | State |
|---|---|---|
| Table of contents, list of figures, list of tables | script, then `target-counter()` | done |
| Entry with the text of its target | `target-text()` | done |
| Keyword index: each word once, with all its pages, the same page only once ("3, 5, 7") | page callback | done |
| Ranges of pages ("3-7"), "continued on page 9", totals per page | page callback | done |

**Page callback**: the event `pagelayout` on `window`. It comes after the pages are laid out, and gives the page of each
element. The script can change the document; then the pages are laid out again and the event comes again, until the
pages stay the same, at most 5 times.

```js
addEventListener('pagelayout', e => {
  e.detail.pageCount;            // number of pages
  e.detail.pages.get(element);   // the page the element starts on, from 1
  e.detail.numbers.get(element); // the page number printed there, after counter-reset: page
});
```

- The script must build its list from scratch each time, not add to it.
- During the event the document is in its screen layout, as in `beforeprint`. Changes stay in the document after
  printing.
- The calling program gets the element ids and their pages in the same way: it adds a listener that keeps them in a
  variable, prints, and reads the variable.
- Limit: a document that changes at every event is printed as it is after the fifth.

It cannot do what needs the content of a page while that page is made, such as moving one line to another page by
script. Page breaks in CSS are for that.

## The script API of paged.js

`standin/paged.polyfill.js` takes the place of the file of that name in a template, so the template does not change.
Named `paged.js` it waits for the template to start it, like that file. `Paged.ready` is a promise for the program that
prints: it resolves when the hooks are done.

| Function | State |
|---|---|
| `Paged.registerHandlers`, `Paged.Handler` | done |
| `beforeParsed(content)`, `filter(content)`, `afterParsed(parsed)` | done |
| `beforePreview`, `afterPreview(pages)`, `afterRendered(pages)` | done, but `pages` is empty |
| `PagedConfig`: `auto`, `before`, `after`, `content`, `stylesheets`, `renderTo` | done |
| `Previewer.preview()` | done, resolves when the document is ready to print |

The ZipReport templates and documentation use only `beforeParsed`, to make a table of contents, and `afterPreview`, to
say that the report is ready. The stand-in covers both.

It also does what paged.js does for each document: Letter with margins of one inch when `@page` says nothing, no margin
on `body`, the font of `body` in the margin boxes, and its background on the whole sheet.

Differences:

- The number of pages is not known before printing. Reading `pages.length` gives 0 and a warning; use `counter(pages)`
  or the event `pagelayout`.
- An absolute box with a `top` or `bottom` and no positioned ancestor is placed on the first page, as in CSS. paged.js
  places it on its own page. Without them, it is placed in its own section.
- `height: 100%` directly in `body` is the height of the page only when all pages have the same margins.
- An `@page :left` rule inside another `@page` rule is not CSS, and does nothing. paged.js uses its margins for all pages.

**Left out**, by decision of 27 December 2026: the hooks that run while paged.js makes the pages (`beforePageLayout`,
`renderNode`, `layoutNode`, `onOverflow`, `onBreakToken`, `finalizePage`, …), its style sheet hooks, and its page
elements (`.pagedjs_page`). Their main use, dynamic indexes, is covered above.
