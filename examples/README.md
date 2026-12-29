# Examples

Sixteen documents that show what zchromium prints. Each is one HTML file with its style sheet inside, to read and to copy from.
The results are in [`pdf`](pdf).

```sh
go run ./examples               # all of them, to out/examples
go run ./examples book invoice  # only these two
go run ./examples -pages book   # also lists each element that has an id, with its page
go run ./examples -out examples/pdf   # prints the files in pdf again
```

`ZCHROMIUM_BIN` names the browser. Add `-no-sandbox` where Linux does not let the browser make its sandbox: see the README
of the project. The files also open in any browser, but only zchromium makes these pages.

## Books and magazines

| Example | Result | What it is |
|---|---|---|
| [book](book/index.html) | [PDF](pdf/book.pdf) | A small book on A5: cover, contents, chapters, notes, index |
| [textbook](textbook/index.html) | [PDF](pdf/textbook.pdf) | A course on B5: equations, notes at the side, exercises with answers, glossary |
| [cookbook](cookbook/index.html) | [PDF](pdf/cookbook.pdf) | Recipes from data: a colour and a tab for each season, index of ingredients |
| [magazine](magazine/index.html) | [PDF](pdf/magazine.pdf) | A magazine: full-page pictures, three columns, a dark page, folios at the outer edge |
| [vertical](vertical/index.html) | [PDF](pdf/vertical.pdf) | Japanese text in vertical lines, with notes |

## Reports and business papers

| Example | Result | What it is |
|---|---|---|
| [report](report/index.html) | [PDF](pdf/report.pdf) | An annual report on A4: cover, figures, tables, landscape pages |
| [quarterly-results](quarterly-results/index.html) | [PDF](pdf/quarterly-results.pdf) | Results of a quarter: key figures, charts, statements, notes with references |
| [board-pack](board-pack/index.html) | [PDF](pdf/board-pack.pdf) | Papers for a board: agenda, watermark, a sheet count for each paper, a risk map |
| [audit-report](audit-report/index.html) | [PDF](pdf/audit-report.pdf) | An internal audit: findings with levels, references between them, 70 tested orders |
| [invoice](invoice/index.html) | [PDF](pdf/invoice.pdf) | An invoice on Letter, made from data by a script |
| [flyer](flyer/index.html) | [PDF](pdf/flyer.pdf) | A flyer for a print shop, with bleed and marks |

## One subject each

| Example | Result | What it is |
|---|---|---|
| [margin-boxes](margin-boxes/index.html) | [PDF](pdf/margin-boxes.pdf) | Margin boxes, page selectors, running headers |
| [footnotes](footnotes/index.html) | [PDF](pdf/footnotes.pdf) | Footnotes in all their forms |
| [page-breaks](page-breaks/index.html) | [PDF](pdf/page-breaks.pdf) | Forced and forbidden breaks, tables, columns, high images |
| [page-sizes](page-sizes/index.html) | [PDF](pdf/page-sizes.pdf) | Pages of nine kinds in one file |
| [pagedjs-template](pagedjs-template/index.html) | [PDF](pdf/pagedjs-template.pdf) | A template made for paged.js, unchanged |

## Where to find a feature

| Feature | Example |
|---|---|
| `size`, landscape, named pages, `margin: auto`, `@page` in `@media`, `@supports` and `@layer` | page-sizes, report |
| Background, border and image on `@page` | report, flyer, page-sizes, margin-boxes |
| `bleed`, `marks`, a gradient on `@page` | flyer, magazine |
| `:first`, `:left`, `:right`, `:blank`, `name:first` | book, page-breaks, margin-boxes, magazine |
| `:nth(An+B)`, `:nth(An+B of name)` | margin-boxes |
| The sixteen margin boxes, their style and sizes | margin-boxes |
| `string-set`, `string()` with `first`, `last`, `start` and `first-except` | margin-boxes, book, audit-report, textbook |
| `position: running()`, `element()` | invoice, report, margin-boxes |
| `counter(page)`, `counter(pages)`, counter styles, `counter-reset: page` | book, report |
| A second count of pages, which starts again with each part | board-pack |
| Tabs at the edge of the page | cookbook |
| Pictures and colour to the edge of the paper | magazine, cookbook |
| MathML | textbook |
| `target-counter()`, `target-text()`, `leader()` | book, report, quarterly-results, audit-report |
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
