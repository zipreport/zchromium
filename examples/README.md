# Examples

Ten documents that show what zchromium prints. Each is one HTML file with its style sheet inside, to read and to copy from.

```sh
go run ./examples               # all of them, to out/examples
go run ./examples book invoice  # only these two
go run ./examples -pages book   # also lists each element that has an id, with its page
```

`ZCHROMIUM_BIN` names the browser. Add `-no-sandbox` where Linux does not let the browser make its sandbox: see the README
of the project. The files also open in any browser, but only zchromium makes these pages.

| Example | What it is |
|---|---|
| [book](book/index.html) | A small book on A5: cover, contents, chapters, notes, index |
| [report](report/index.html) | An annual report on A4: cover, figures, tables, landscape pages |
| [invoice](invoice/index.html) | An invoice on Letter, made from data by a script |
| [flyer](flyer/index.html) | A flyer for a print shop, with bleed and marks |
| [margin-boxes](margin-boxes/index.html) | Margin boxes, page selectors, running headers |
| [footnotes](footnotes/index.html) | Footnotes in all their forms |
| [page-breaks](page-breaks/index.html) | Forced and forbidden breaks, tables, columns, high images |
| [page-sizes](page-sizes/index.html) | Pages of nine kinds in one file |
| [vertical](vertical/index.html) | Japanese text in vertical lines, with notes |
| [pagedjs-template](pagedjs-template/index.html) | A template made for paged.js, unchanged |

## Where to find a feature

| Feature | Example |
|---|---|
| `size`, landscape, named pages, `margin: auto`, `@page` in `@media`, `@supports` and `@layer` | page-sizes, report |
| Background, border and image on `@page` | report, flyer, page-sizes, margin-boxes |
| `bleed`, `marks` | flyer |
| `:first`, `:left`, `:right`, `:blank`, `name:first` | book, page-breaks, margin-boxes |
| `:nth(An+B)`, `:nth(An+B of name)` | margin-boxes |
| The sixteen margin boxes, their style and sizes | margin-boxes |
| `string-set`, `string()` with `first`, `last`, `start` and `first-except` | margin-boxes, book |
| `position: running()`, `element()` | invoice, report, margin-boxes |
| `counter(page)`, `counter(pages)`, counter styles, `counter-reset: page` | book, report |
| `target-counter()`, `target-text()`, `leader()` | book, report |
| Contents, lists of figures and tables | report, book |
| Index with ranges of pages, sums for each page: the event `pagelayout` | book, invoice |
| `break-before`, `break-after`, `break-inside`, `orphans`, `widows` | page-breaks, book |
| `box-decoration-break: clone`, `position: fixed`, columns, floats | page-breaks, report |
| Repeated table heads and feet, captions, rows that do not split | page-breaks, report, invoice |
| `float: footnote`, `::footnote-call`, `::footnote-marker`, `@footnote` | footnotes, book |
| `footnote-policy`, `footnote-display`, numbers for each page, long notes | footnotes |
| `bookmark-level`, `bookmark-label` | book, report |
| Vertical text, ruby | vertical |
| `Paged.Handler`, `Paged.registerHandlers` | pagedjs-template |

The companies, people and figures in the documents are invented. The text of `vertical` is the start of a novel by Natsume
Soseki (1905), which is in the public domain. Its font is a part of Noto Serif CJK, and the other fonts are those in
`tests/features/fonts`, where their licences are too.

Two things to know when you write such documents: a gradient as the background of `@page` does not print, so use an SVG
image, and an element that goes past the bottom of a page starts a new page, even with a `bleed`.
