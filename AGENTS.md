# Making templates for zchromium

For agents, and people, who write HTML that zchromium prints to PDF. It says how to work, what the engine can do, how each
feature is written, and what goes wrong. To change the engine itself, read `README.md`, `FEATURES.md` and `tests/battery/README.md`.

Every example under a "```html" line in this file prints as it stands: save it, print it, look at it.

**Contents:** [How to work](#how-to-work) · [Rules](#rules) · [Start here](#start-here) · [Pages](#pages) ·
[Margin boxes](#margin-boxes) · [Running headers](#running-headers) · [Page numbers](#page-numbers) ·
[References and contents](#references-and-contents) · [Footnotes](#footnotes) · [Breaks](#breaks) · [Tables](#tables) ·
[Full pages, bleed and marks](#full-pages-bleed-and-marks) · [Scripts and data](#scripts-and-data) ·
[Indexes and totals](#indexes-and-totals) · [Charts, drawings and 3D](#charts-drawings-and-3d) · [Fonts](#fonts) ·
[The PDF file](#the-pdf-file) · [Templates made for paged.js](#templates-made-for-pagedjs) · [What does not exist](#what-does-not-exist) ·
[When it looks wrong](#when-it-looks-wrong) · [Before you say it is done](#before-you-say-it-is-done) · [Examples to copy from](#examples-to-copy-from)

## How to work

zchromium has no window. A normal browser opens the same file, but shows it as one long screen, and its print preview leaves out what only
zchromium knows: footnotes, running headers, page numbers in the text. **So the only preview is the PDF. Print, make pictures of the pages, and look at them.**

```sh
export ZCHROMIUM_BIN=/path/headless_shell
scripts/preview.sh template.html            # to out/preview: page.pdf, page-1.png ..., sheet.png with all pages, page.txt
DPI=110 scripts/preview.sh template.html    # larger pictures, for details
ZCHROMIUM_FLAGS=--no-sandbox scripts/preview.sh template.html   # where Linux does not allow the sandbox
```

It needs poppler (`pdftoppm`, `pdftotext`, `pdfinfo`) and, for `sheet.png`, ImageMagick. It also shows what the page writes to the console,
and that is where the errors of its scripts are. Without the script:

```sh
headless_shell --no-pdf-header-footer --generate-pdf-document-outline --virtual-time-budget=10000 \
  --print-to-pdf=out.pdf file:///full/path/template.html
pdftoppm -r 60 -png out.pdf page && pdftotext -layout out.pdf -
```

The loop:

1. Write the page rules and one page of content. Print it and look.
2. Add the rest in parts. Print and look after each. A fault is easy to find when only one thing changed.
3. Look at `sheet.png` first, for the whole: empty pages, half-empty pages, a heading alone at the foot, the wrong side.
4. Then look at single pages at 110 dpi or more, for the details: labels over lines, cut text, wrong numbers.
5. Print with the smallest and the largest data that can come: no rows, 1 row, 500 rows, a very long name.

Looking at the CSS is not looking at the page. Do not say that a layout is right before you have seen its picture.

To make only the PDF, `zchromium -wait window.done template.html out.pdf` (`go install ./cmd/zchromium`) does it, and reports script errors and missing pictures.

From Go, with [rod](https://github.com/go-rod/rod):

```go
l, err := zchromium.NewLauncher(ctx) // set switches here: l.Set("pdf-raster-dpi", "150")
browser := rod.New().ControlURL(l.MustLaunch()).MustConnect()
r, err := zchromium.PDF(browser.MustPage(url), &proto.PagePrintToPDF{
	PreferCSSPageSize:       true, // the size of @page
	PrintBackground:         true,
	GenerateTaggedPDF:       true,
	GenerateDocumentOutline: true, // bookmarks
})
```

`PDF` waits for the page, its fonts and its images, and for `window.Paged.ready` (see [Scripts and data](#scripts-and-data)).

## Rules

The faults that cost the most time. Each of them was made while writing `examples/`.

1. **Nothing may be wider than the page area.** One wide element makes Chromium print the *whole document* smaller: all text shrinks and
   full-page pictures end before the foot of the paper. Put `html { overflow-x: clip }` in every template; then only the wide thing is cut.
   Still fix the wide thing.
2. **No negative `margin-top` at the top of a page.** The box goes to the foot of the page before. To reach the edge of the paper, give the page
   a name and a margin of 0: see [Full pages](#full-pages-bleed-and-marks).
3. **Say `size` and `margin` in `@page`**, always. Without them the paper is that of the print options, often Letter.
4. **`body { margin: 0 }`.** Its margin of 8px is added to that of the page.
5. **Use mm and pt**, not px or vw, for paper. A px is 1/96 inch: 0.2646 mm, 0.75pt.
6. **Scripts must not measure the layout.** While they run, the window is 800 × 600 px and there are no pages. `getBoundingClientRect` and
   `clientWidth` give the size on that screen, not on paper. Draw with an SVG `viewBox`, and size things in CSS. Many chart libraries measure: give them a fixed size.
7. **Do all the work of scripts at once, while the page loads**, or tell when it is done. What comes later is not in the PDF.
8. **From `file://`, `fetch()`, `import` and `<script type="module" src>` are refused.** Use classic scripts: `<script src="data.js">` with `const DATA = {...}`.
9. **Page numbers are text of CSS.** Never write one into the HTML; use `target-counter()`. It stays right when the text changes.
10. **Turn off the margin boxes of pages that must be bare**, one by one, with `content: none`.
11. **Do not use `position: absolute` to put something on "page 5".** There is no page 5 before the layout. Put the box in the flow, in a block of the
    height of the page with `position: relative`.
12. **`position: fixed` is on every page.** Good for a watermark, wrong for everything else.

## Start here

A complete small report. Copy it, and take away what is not needed.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Harbour report</title>
<style>
@page {
  size: A4;
  margin: 25mm 20mm 22mm;
  font: 8pt sans-serif; color: #667;                 /* for the margin boxes */
  @top-left { content: string(chapter); }
  @top-right { content: "Harbour report"; }
  @bottom-right { content: counter(page) " / " counter(pages); }
  @footnote { border-top: 0.5pt solid #667; padding-top: 2mm; margin-top: 4mm; }
}
@page cover { margin: 0; @top-left { content: none; } @top-right { content: none; } @bottom-right { content: none; } }

html { overflow-x: clip; font: 10pt/1.5 serif; color: #223; }
body { margin: 0; }
h1, h2 { line-height: 1.15; break-after: avoid; }
h1 { break-before: page; string-set: chapter content(); }
p { orphans: 3; widows: 3; }
figure, tr { break-inside: avoid; }
thead { display: table-header-group; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; border-bottom: 0.5pt solid #ccd; padding: 1.5mm 2mm 1.5mm 0; }

.cover { page: cover; height: 297mm; box-sizing: border-box; padding: 90mm 25mm; background: #17324d; color: #fff; }
.cover .title { font-size: 40pt; line-height: 1.1; }
.toc a { display: block; color: inherit; text-decoration: none; }
.toc a::after { content: leader(dotted) target-counter(attr(href), page); }
.ref::after { content: target-counter(attr(href), page); }
.fn { float: footnote; font-size: 8pt; line-height: 1.4; }
</style>
</head>
<body>
<section class="cover"><div class="title">Harbour report</div><p>Year 2026</p></section>
<h1 style="string-set: chapter 'Contents'; bookmark-level: none">Contents</h1>
<nav class="toc"><a href="#traffic">Traffic</a><a href="#money">Money</a></nav>
<h1 id="traffic">Traffic</h1>
<p>More ships came than in the year before.<span class="fn">Counted at the lighthouse, not at the quay.</span></p>
<table><thead><tr><th>Month<th>Ships</thead><tbody><tr><td>January<td>41<tr><td>February<td>38</tbody></table>
<h1 id="money">Money</h1>
<p>There were more ships: see page <a class="ref" href="#traffic"></a>.</p>
</body>
</html>
```

## Pages

```html
<!DOCTYPE html>
<style>
@page { size: A5; margin: 20mm 15mm; }
@page :first { margin-top: 60mm; }                    /* the first page of the document */
@page :left  { margin: 20mm 20mm 20mm 12mm; }         /* even pages, on the left of an open book */
@page :right { margin: 20mm 12mm 20mm 20mm; }
@page wide   { size: A4 landscape; margin: 15mm; }    /* pages with a name */
@page wide:first { background: #eef4fa; }             /* the first of each group of these pages */
body { margin: 0; }
.wide { page: wide; }
</style>
<p>An upright page.</p>
<div class="wide">A page on its side, for a wide table.</div>
<p>Upright again.</p>
```

- `size`: `A0` to `A10`, `B4`, `B5`, `letter`, `legal`, `ledger`, the envelopes `DL`, `C4`, `C5`, `C6`, or two lengths: `size: 210mm 270mm`. With a name, `landscape`.
  One file can have pages of many sizes.
- `page: name` on an element puts it on pages of that name. A change of name starts a new page, so no `break-before` is needed. Two blocks that follow
  one another with the same name share their pages.
- Selectors: `:first`, `:left`, `:right`, `:blank` (left empty by a forced break), `:nth(2n+1)`, `:nth(2 of wide)`, `name`, `name:first`, `name:left`, and lists:
  `@page a, b:left`. A name is stronger than `:first` and `:blank`, and these are stronger than `:left` and `:right`.
- A rule only changes what it says. `@page wide { size: A4 landscape }` keeps the margins and margin boxes of `@page`.
- `background`, `border` and `padding` on `@page` work, gradients and images too. The colour of `html` goes over the margins, that of `body` does not.
- `@page` can stand in `@media print`, `@supports` and `@layer`. `var()` works in it, from `:root`. `rem` too.
- `margin: auto` with a `width` and `height` centres the area. `100vw` and `100vh` are the page area, without the margins.

## Margin boxes

Sixteen boxes stand in the margins of each page. They are written inside `@page`.

```
            top-left-corner | top-left     top-center     top-right | top-right-corner
            left-top                                                  right-top
            left-middle                                               right-middle
            left-bottom                                               right-bottom
         bottom-left-corner | bottom-left bottom-center bottom-right | bottom-right-corner
```

```html
<!DOCTYPE html>
<style>
:root { --accent: #b4532a; }
@page {
  size: A5; margin: 25mm 20mm;
  font: 8pt sans-serif; color: #556;                  /* all boxes inherit from here */
  @top-left { content: "Report"; font-weight: bold; color: var(--accent); }
  @top-right { content: "Draft\A not for release"; white-space: pre; }
  @bottom-left-corner { content: ""; background: var(--accent); }
  @bottom-center { content: "Page " counter(page) " of " counter(pages); border-top: 0.5pt solid #556; vertical-align: top; padding-top: 2mm; }
  @right-middle { content: "Confidential"; writing-mode: vertical-rl; color: var(--accent); }
}
@page :left { @bottom-left { content: counter(page, lower-roman); } @bottom-center { content: none; } }
body { margin: 0; }
</style>
<p>One</p><p style="break-before: page">Two</p>
```

- A box without `content` is not there. `content: ""` makes an empty one, for a colour or a line.
- The boxes of one side share its width. A box with a long text takes more. Set `width` to fix it. Long text wraps.
- Pictures: `content: url("logo.svg")`, or a `background`. For HTML in a box, use a running element.
- Text of the document cannot go in a box as such. `string()` and `element()` bring it there.

## Running headers

**`string-set`** keeps the text of an element, and `string()` prints it in a margin box.

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 20mm 12mm; font: 8pt sans-serif;
  @top-left { content: string(chapter); }
  @top-right { content: string(section, first-except); }
  @bottom-left { content: "from " string(word, first) " to " string(word, last); } }
body { margin: 0; }
h1 { string-set: chapter counter(ch) ". " content(); counter-increment: ch; break-before: page; }
h2 { string-set: section content(); }
b { string-set: word content(); }
</style>
<h1>Birds</h1><h2>Gulls</h2><p><b>Albatross</b>, <b>Gull</b>, <b>Tern</b></p>
<p style="break-before: page">On this page the section stands at the top: <b>Wren</b>.</p>
<h1>Fish</h1><h2>Rays</h2><p><b>Manta</b>, <b>Skate</b></p>
```

| | Gives |
|---|---|
| `string(x)`, `string(x, first)` | the first value set on this page, else the one that holds from before |
| `string(x, last)` | the last value set on this page. Good for "from … to …" |
| `string(x, start)` | the value at the top of the page |
| `string(x, first-except)` | as `first`, but nothing on the page that sets it. Good to leave out the header under a chapter title |

`string-set` takes strings, `content()`, `content(before)`, `content(first-letter)`, `attr(title)`, `counter()`, and more than one name: `string-set: a content(), b attr(id)`.
For a header that differs from the title, set a string: `<h1 style="string-set: chapter 'Short title'">`.

**`position: running()`** takes a whole element, with pictures and styles, out of the text and into a box.

```html
<!DOCTYPE html>
<style>
@page { size: A5; margin: 30mm 15mm 20mm; @top-center { content: element(head); width: 100%; } @bottom-right { content: "Page " counter(page) " " element(sign); } }
body { margin: 0; font: 10pt sans-serif; }
.head { position: running(head); display: flex; justify-content: space-between; border-bottom: 1pt solid #17324d; padding-bottom: 2mm; }
.sign { position: running(sign); font-weight: bold; }
</style>
<div class="head"><b>Quay &amp; Sons</b><span>Invoice 1042</span></div><span class="sign">QS</span>
<p>First page.</p>
<div class="head"><b>Quay &amp; Sons</b><span>Invoice 1042, continued</span></div>
<p style="break-before: page">Second page.</p>
```

- Put it **before** the content of the first page that shall have it. It holds until the next one of the same name.
- It takes no room in the text. The margin must be high enough for it: a header of 20 mm needs a `margin-top` of more than that.
- It inherits from its place in the document, not from the margin box. `element(x, last)` and `first-except` work as with
  `string()`. `element(x, start)` is empty on the page of the first one.

## Page numbers

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 15mm; @bottom-center { content: counter(page); } }
@page front { @bottom-center { content: counter(page, lower-roman); } }
@page body:first { counter-set: page 1; }              /* the numbers start again */
body { margin: 0; } .front { page: front; } .body { page: body; } .n { break-before: page; }
.here::before { content: counter(page); }
</style>
<div class="front"><p>Title</p><p class="n">Preface</p></div>
<div class="body"><p>Chapter one is page 1</p><p class="n">and this is page 2. This is page <b class="here"></b> of the text.</p></div>
```

- `counter(page)` and `counter(pages)` work in margin boxes and in the text (`::before`, `::after`).
- Start again: `counter-set: page 1` in `@page name:first`, or `counter-reset: page 1` on an element of the document that begins a page.
  `counter-reset: page` in a plain `@page` rule is only for that page, and the next goes on as if it were not there.
- `counter(pages)` counts all sheets of the file, also after a new start.
- "Page 3 of 5 *of this part*": see the `board-pack` example.

## References and contents

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 15mm; @bottom-center { content: counter(page); } }
body { margin: 0; counter-reset: ch; } h1 { break-before: page; counter-increment: ch; } h1::before { content: counter(ch) ". "; }
.toc a { display: block; color: inherit; text-decoration: none; }
.toc a::before { content: target-counter(attr(href), ch) ". "; }
.toc a::after { content: leader(dotted) target-counter(attr(href), page); }
.see::after { content: " “" target-text(attr(href)) "” on page " target-counter(attr(href), page); }
</style>
<nav class="toc"></nav>
<h1 id="tides">Tides</h1><p>See <a class="see" href="#wind"></a>.</p>
<h1 id="wind">Wind</h1><p>See <a class="see" href="#tides"></a>.</p>
<script>
// The list is made from the headings, so that it cannot forget one.
document.querySelector('.toc').innerHTML = [...document.querySelectorAll('h1')]
  .map(h => `<a href="#${h.id}">${h.textContent}</a>`).join('');
</script>
```

- `target-counter(attr(href), page)`: the page of the target. With a style: `target-counter(attr(href), page, lower-roman)`. With another counter: `target-counter(attr(href), fig)`.
  `target-counters(attr(href), item, ".")` gives "2.1.3".
- `target-text(attr(href))`: its text. `target-text(attr(href), before)`, `after`, `first-letter`: its generated text.
- `leader(dotted)`, `leader(solid)`, `leader(space)`, `leader(". ")` fill the line. The link must be a block, and the leader and number stand in one `content`.
- The target must have an `id`, and the link a `href="#id"`. Any attribute works: `target-counter(attr(data-to), page)`.
- An element with an `id` that is not displayed is on no page.

## Footnotes

The note stands in the text, at the place of its call. CSS moves it to the foot of the page.

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 15mm; counter-reset: footnote;            /* numbers start again on each page */
  @footnote { border-top: 0.5pt solid #333; padding-top: 1.5mm; margin-top: 3mm; max-height: 40mm; } }
body { margin: 0; font: 10pt/1.4 serif; }
.fn { float: footnote; font-size: 8pt; footnote-policy: line; }
.fn::footnote-call { color: #b4532a; font-weight: bold; }
.fn::footnote-marker { font-weight: bold; }
</style>
<p>The tide was late.<span class="fn">By eleven minutes, as <i>A.</i> wrote.</span> Nobody saw it.<span class="fn">Nobody who said so.</span></p>
```

- Write the note as an inline element (`span`), directly after the word, without a space. A `div` in a `p` closes the `p` in HTML.
- A note inherits from its place: in a bold heading it is bold, in a cell aligned to the right it is too. Set `font-weight`, `text-align` and `text-indent` on `.fn`.
- `footnote-policy`: `auto` lets the note go on on the next page, `line` moves the line with it, `block` the whole paragraph.
- `footnote-display`: `block`, `inline` (short notes share a line), `compact` (the browser chooses).
- Numbers go through the document. `@page { counter-reset: footnote }` starts them on each page; `counter-reset: footnote` on a `section`, in each section.
- Other marks: `.fn::footnote-call { content: counter(footnote, lower-alpha); }`, and the same on `::footnote-marker`.
- They work in tables, lists, grids and headings. In a heading that goes in a header or the contents, `content()` leaves the note out, but a script that reads `textContent` does not.

## Breaks

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 15mm; } @page :blank { @top-center { content: "left empty on purpose"; } }
body { margin: 0; }
.chapter { break-before: right; }                      /* on the right side of an open book; an empty page comes if needed */
h2 { break-after: avoid; }                              /* never alone at the foot */
.card { break-inside: avoid; border: 1pt solid #889; padding: 3mm; box-decoration-break: clone; }
p { orphans: 3; widows: 3; }                            /* lines that stay together at the foot and at the top */
</style>
<div class="chapter"><h2>One</h2><p>Text</p><div class="card">Stays in one piece.</div></div>
<div class="chapter"><h2>Two</h2><p>Text</p></div>
```

- `break-before`, `break-after`: `page`, `left`, `right`, `recto`, `verso`, `avoid`, `column`. `break-inside: avoid`.
- `break-inside: avoid` on something higher than a page does nothing good: it moves to a new page and breaks there. Set it on rows and cards, not on the section around them.
- A forced break on the first or last element adds no empty page.
- `box-decoration-break: clone` draws the border and padding on both parts of a box that breaks.
- Columns: `columns: 2`, with `column-span: all` for something over both, and `break-inside: avoid` on its figures. Columns are balanced, so text and pictures may stand in another order than you think: look.
- `text-align: justify` needs `hyphens: auto` and a `lang` on `html`.

**Pages that should be full.** The engine does not fill pages for you. When a page ends half empty, a high box did not fit. Make the picture smaller, move it earlier or
later, let the box break, or add content. For a designed document, such as a magazine or brochure, give each page a `section` with `break-before: page`, and size its pictures so that it is full.

## Tables

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 15mm; } body { margin: 0; font: 9pt sans-serif; }
table { border-collapse: collapse; width: 100%; }
thead { display: table-header-group; } tfoot { display: table-footer-group; }     /* on each page of the table */
tr { break-inside: avoid; } th, td { padding: 1.5mm; border-bottom: 0.5pt solid #ccd; text-align: left; }
.num { text-align: right; font-variant-numeric: tabular-nums; }
caption { text-align: left; font-weight: bold; padding-bottom: 2mm; }
.last { break-before: avoid; font-weight: bold; }                                  /* the total is not alone on a page */
</style>
<table><caption>Ships</caption><thead><tr><th>Name<th class="num">Tons</thead><tbody id="rows"></tbody></table>
<script>
const ships = Array.from({ length: 40 }, (_, i) => ({ name: 'Ship ' + (i + 1), tons: 900 + i * 37 })), n = v => v.toLocaleString('en-GB');
rows.innerHTML = ships.map(s => `<tr><td>${s.name}<td class="num">${n(s.tons)}`).join('')
  + `<tr class="last"><td>Together<td class="num">${n(ships.reduce((a, s) => a + s.tons, 0))}`;
</script>
```

- A `tfoot` comes on every page of the table. A grand total that must stand only at the end is a last row, not a `tfoot`.
- Sums for each page ("carried forward") need the page of each row: see [Indexes and totals](#indexes-and-totals).
- For a table with many columns, use a landscape page with a name, a smaller font, `table-layout: fixed` with widths in `col`, and `overflow-wrap: anywhere` for long codes.

## Full pages, bleed and marks

A picture over the whole page needs a page without margins, and a block of its height.

```html
<!DOCTYPE html>
<style>
@page { size: 170mm 240mm; margin: 20mm 15mm; @bottom-center { content: counter(page); } }
@page plate { margin: 0; @bottom-center { content: none; } }
body { margin: 0; }
.plate { page: plate; position: relative; height: 240mm; overflow: hidden; color: #fff; }
.plate + .plate { break-before: page; }                 /* two plates have the same page name: say the break */
.plate .pic { position: absolute; inset: 0; background: linear-gradient(#17324d, #6fa3c7); }
.plate .text { position: absolute; left: 15mm; right: 15mm; bottom: 15mm; }
/* One picture over two facing pages: each page shows its half. */
.spread { break-before: left; } .spread .pic { width: 200%; right: auto; } .spread + .plate .pic { width: 200%; right: auto; left: -100%; }
</style>
<div class="plate"><div class="pic"></div><div class="text"><h1>A cover</h1></div></div>
<div class="plate spread"><div class="pic" style="background: linear-gradient(90deg, #17324d, #e9b872)"></div><div class="text">Left half</div></div>
<div class="plate"><div class="pic" style="background: linear-gradient(90deg, #17324d, #e9b872)"></div><div class="text">Right half</div></div>
<p>Text again, with margins.</p>
```

- With a picture file: `<img class="pic" style="width: 100%; height: 100%; object-fit: cover">`. For text on a photo, put a gradient from clear to dark over it.
- A picture at the head and text under it: a named page with `margin: 0 0 20mm`, and the side margins on the text inside.
- For print, 250 to 300 pixels for each inch at the final size are enough: a full A4 page is 2480 × 3508. Make larger photos smaller first, or the PDF is very large.

**For a print shop**, the paper is larger than the page, and is cut:

```html
<!DOCTYPE html>
<style>
@page { size: A6; margin: 12mm; bleed: 3mm; marks: crop cross; background: #dcebf5; }
body { margin: 0; }
.strip { position: absolute; left: calc(-12mm - 3mm); top: calc(-12mm - 3mm); width: calc(105mm + 6mm); height: 30mm; background: #17324d; }
</style>
<div class="strip"></div>
<p style="margin-top: 25mm">The dark strip goes 3 mm over the edge on three sides.</p>
```

Past the top and the bottom only positioned boxes go into the bleed, and only when all of the box ends there. Text never does. The background of `@page` fills the bleed.

## Scripts and data

Scripts run once, before the pages are made. They can build anything: read data, make tables, draw.

```html
<!DOCTYPE html>
<style>@page { size: A6; margin: 15mm; } body { margin: 0; font: 10pt sans-serif; }</style>
<div id="out"></div>
<script>
const DATA = { customer: 'Quay <& Sons>', lines: [{ text: 'Rope', count: 3, price: 12.5 }, { text: 'Paint', count: 1, price: 48 }] };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const money = v => v.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
out.innerHTML = `<h1>${esc(DATA.customer)}</h1>` + DATA.lines.map(l => `<p>${l.count} × ${esc(l.text)}: ${money(l.count * l.price)}</p>`).join('');
</script>
```

- **Escape data** before it goes into `innerHTML`, always.
- Say the locale and, for dates, the `timeZone`. The machine that prints may have others.
- Files on disk: `data.js` with `const DATA = …;` and `<script src="data.js">`. `fetch` and modules only work from a server, `http://localhost` too.

**When work goes on after the load** (`fetch`, a timer, a library with promises):

- From Go, `zchromium.PDF` waits for the promise `window.Paged.ready`. Set it while the page loads, and resolve it at the end:

  ```js
  window.Paged = { ready: (async () => { const data = await (await fetch('/data.json')).json(); build(data); })() };
  ```

- From the command line, `--virtual-time-budget=10000` lets up to 10 seconds of timers and requests go by. `scripts/preview.sh` sets it.
- Other drivers: wait for a sign of your own, then print.

An error in a script stops that script, not the printing: the PDF is made, with a part missing. Read the console.

## Indexes and totals

Which page an element is on is known only after the layout. The event `pagelayout` comes then. The script may change the document; the pages are made again and the
event comes again, until nothing moves, at most 5 times.

```html
<!DOCTYPE html>
<style>@page { size: A6; margin: 15mm; @bottom-center { content: counter(page); } } body { margin: 0; } .n { break-before: page; }</style>
<p>The <dfn data-ix="tide">tide</dfn> and the <dfn data-ix="moon">moon</dfn>.</p>
<p class="n">The <dfn data-ix="tide">tide</dfn> again.</p><p class="n">And the <dfn data-ix="tide">tide</dfn>, <dfn data-ix="moon">moon</dfn>.</p>
<section class="n"><h2>Index</h2><ul id="index"></ul></section>
<script>
addEventListener('pagelayout', e => {
  const words = new Map();
  for (const x of document.querySelectorAll('[data-ix]')) {
    if (!words.has(x.dataset.ix)) words.set(x.dataset.ix, new Set());
    words.get(x.dataset.ix).add(e.detail.numbers.get(x));
  }
  index.innerHTML = [...words].sort(([a], [b]) => a.localeCompare(b)).map(([w, p]) => `<li>${w}, ${[...p].join(', ')}</li>`).join('');
});
</script>
```

- `e.detail.pageCount`: the number of sheets. `e.detail.pages.get(element)`: the sheet on which it starts, from 1. `e.detail.numbers.get(element)`: the number printed there.
- **Build the list new each time**, do not add to it. Keep its height much the same from one event to the next, or the pages never settle: for sums on each page, reserve the row first and fill it in the event.
- For contents and references you do not need it: `target-counter()` is simpler.
- Ranges ("3–7") are in `examples/book`, sums for each page in `examples/invoice`. To get the pages of elements into your program, see `examples/main.go -pages`.

## Charts, drawings and 3D

**Use inline SVG, made by a script.** It stays sharp, small and searchable. Give it a `viewBox` in millimetres of its place on paper; then lengths and font sizes are true.

```html
<!DOCTYPE html>
<style>@page { size: A6; margin: 15mm; } body { margin: 0; } svg { display: block; width: 100%; } svg text { font: 2.8px sans-serif; fill: #556; }</style>
<svg id="chart" viewBox="0 0 75 45" role="img" aria-label="Rain in millimetres: January 147, February 111, March 96"></svg>
<script>
const rain = [['Jan', 147], ['Feb', 111], ['Mar', 96]], most = 160, y = v => 40 - v / most * 34;
chart.innerHTML = [0, 50, 100, 150].map(v => `<path d="M8 ${y(v)}H75" stroke="#ccd" stroke-width=".2"/><text x="7" y="${y(v) + 1}" text-anchor="end">${v}</text>`).join('')
  + rain.map(([m, v], i) => `<rect x="${14 + i * 20}" y="${y(v)}" width="12" height="${40 - y(v)}" fill="#2a6ca8"/><text x="${20 + i * 20}" y="44" text-anchor="middle">${m}</text>`).join('');
</script>
```

- In a classic script, `top`, `name`, `status`, `parent` and others are already of `window`: `const top` is an error that stops the whole script, and `var name` turns
  into a string. Take other names, or put the code in a block: `{ const top = 1; }`.
- Libraries: switch off animation, set width and height, and choose SVG output (D3, ECharts with `renderer: 'svg'`). A chart that is still growing prints half grown.
- `canvas` prints as an image with its own pixels. For 300 dpi at 80 mm, make it 945 pixels wide and set its width in CSS.
- WebGL works, with `--enable-unsafe-swiftshader` where there is no graphics card. Create the renderer with `preserveDrawingBuffer: true`, render once, and put `canvas.toDataURL()` in an `<img>`.
  three.js must be one classic script. `examples/brochure` has all of this, and turns a 3D model into vector drawings.
- Blurred shadows and `blur()` become images of 300 dpi; `--pdf-raster-dpi` changes it. `blur()` and `drop-shadow()` do so with the text inside, so set them on a box behind the text.

## Fonts

- Bring the fonts with `@font-face` and a file next to the template. Fonts of the system differ from machine to machine, and then the line breaks and pages differ too.
- A font without the bold file gets a drawn, false bold. Load each weight that you use.
- All fonts are embedded in the PDF, only with the letters used. Check with `pdffonts out.pdf`.
- `font-variant-numeric: tabular-nums` for columns of numbers, if the font has them.
- MathML, ruby and vertical text (`writing-mode: vertical-rl`) work.

## The PDF file

- **Bookmarks**: from `h1` to `h6`, when the outline is on (`--generate-pdf-document-outline`, `GenerateDocumentOutline`). `bookmark-level: none` leaves one out, `bookmark-level: 2` puts any element in,
  `bookmark-label: attr(title)` gives another text.
- **Links**: `<a href>` is clickable, inside the file and to the web.
- **Tags**, for screen readers: use real headings, lists, `th`, and `alt` on images; set `lang` and `<title>`. The title is also that of the PDF.
- **Colours**: write `print-color-adjust: exact` only when the program prints without backgrounds. The command line and `zchromium.PDF(page, nil)` print them.
- All colours are RGB. There is no CMYK.

## Templates made for paged.js

Put `standin/paged.polyfill.js` in the place of the file `paged.polyfill.js`. The template does not change. The handlers `beforeParsed`, `filter`, `afterParsed`, `beforePreview`, `afterPreview`,
`afterRendered` and `PagedConfig` work. The hooks for single pages (`renderNode`, `layoutNode`, `finalizePage`, …) and the elements `.pagedjs_page` do not exist: use CSS or `pagelayout`.

For a new template do not use it. Nothing here needs it.

## What does not exist

Do not write these; they do nothing here:

| Not there | Instead |
|---|---|
| `float: top`, `float: bottom` | place the figure by hand, or at the start of a page |
| `margin-break` | a `margin-top` stays after a forced break and goes after another |
| The number of pages in a script before printing | `counter(pages)`, or `pagelayout` |
| `leader()` that fills a margin box | a border, or a background |
| `device-cmyk()` | convert the PDF afterwards |
| Text that stays text under `blur()`, `drop-shadow()` | `text-shadow` |
| Moving content to another page by script | breaks in CSS |
| `@page :left` inside another `@page` | `@page name:left` |

## When it looks wrong

| You see | It is |
|---|---|
| All text a little too small, full pages end before the foot | something is wider than the page: rule 1. Look for a table, a long word, an image without `max-width: 100%`, a negative side margin |
| A strip of the next page at the foot of this one | a negative `margin-top` at the top of a page: rule 2 |
| Date, title and address in the margins | `--no-pdf-header-footer` is missing, or `DisplayHeaderFooter` is on |
| An empty page | content some tenths of a millimetre higher than the page: take the borders and paddings into the height with `box-sizing: border-box`. Or `break-before: left` or `right`, which may need one |
| White at the edge of a full page | the page still has a margin: the name in `page:` and in `@page` differ, or the element is not the one with `page:` |
| The header is missing on the first pages | `string-set` or `running()` stands later in the document |
| The header has the text of the next chapter | `string(x)` takes the first of the page: use `string(x, start)` or `first-except` |
| A page number of 0, or none | no element with that `id`, or it is not displayed |
| Picture missing, or its `alt` text in its place | a wrong path; it is relative to the HTML file. For a file on disk **nothing in the console** tells you: `pdfimages -list` shows which are there |
| A part made by a script missing | an error (read the console), or it came too late: [Scripts and data](#scripts-and-data) |
| Two things with the same page name on one page | add `break-before: page` |
| Text of a note large, bold or to the right | it inherits from its place: set these on the note |
| A dash or box in place of a letter | the font does not have it: add a font after it in `font-family` |
| It prints otherwise on another machine | fonts of the system: [Fonts](#fonts) |

To find a fault: take away half of the document, print, and go on with the half that shows it. `* { outline: 0.2pt solid red }` shows the boxes.

## Before you say it is done

- [ ] You have looked at the picture of **every** page, not only the first.
- [ ] No page is empty or half empty by accident. No heading stands alone at the foot.
- [ ] `pdftotext -layout` has all the text, also the last row and the last note.
- [ ] The numbers in the contents are those printed on the pages.
- [ ] The console has no errors.
- [ ] It holds with no data, with little, with much, and with long names.
- [ ] `pdfinfo` gives the right size, title and "Tagged: yes". `pdffonts` says that all fonts are embedded.
- [ ] Photos, fonts and libraries of others have their licence and author in the document or next to it.

## Examples to copy from

In [`examples/`](examples/README.md), each with its PDF. The table "Where to find a feature" there goes from a feature to a file.

| For | Take |
|---|---|
| A report with cover, contents, figures, landscape tables | `report`, `quarterly-results` |
| Papers with a watermark, and page counts for each part | `board-pack` |
| Findings with references between them, long tables | `audit-report` |
| An invoice from data, with sums for each page | `invoice` |
| A book with notes and an index | `book`, `textbook` |
| A magazine with photos and columns | `magazine`, `porto` |
| A brochure with 3D pictures and drawings | `brochure` |
| A flyer for a print shop | `flyer` |
| One feature at a time | `margin-boxes`, `footnotes`, `page-breaks`, `page-sizes` |

`tests/battery/*.txt` has the smallest example of each feature, with what every page must show. [`FEATURES.md`](FEATURES.md) has the limits of each.
