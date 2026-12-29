# Examples

Eighteen documents that show what zchromium prints. Each is an HTML file with its style sheet inside, to read and to copy from.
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
| [porto](porto/index.html) | [PDF](pdf/porto.pdf) | A travel magazine about Porto: photos over two pages, a map, a chart, a credit at each photo and the list of licences |
| [vertical](vertical/index.html) | [PDF](pdf/vertical.pdf) | Japanese text in vertical lines, with notes |

## Reports and business papers

| Example | Result | What it is |
|---|---|---|
| [report](report/index.html) | [PDF](pdf/report.pdf) | An annual report on A4: cover, figures, tables, landscape pages |
| [quarterly-results](quarterly-results/index.html) | [PDF](pdf/quarterly-results.pdf) | Results of a quarter: key figures, charts, statements, notes with references |
| [board-pack](board-pack/index.html) | [PDF](pdf/board-pack.pdf) | Papers for a board: agenda, watermark, a sheet count for each paper, a risk map |
| [audit-report](audit-report/index.html) | [PDF](pdf/audit-report.pdf) | An internal audit: findings with levels, references between them, 70 tested orders |
| [brochure](brochure/index.html) | [PDF](pdf/brochure.pdf) | A product brochure made by a script with three.js: 3D pictures, an exploded view, a cutaway, and a drawing on A3 with dimensions |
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
| Pictures and colour to the edge of the paper | magazine, porto, cookbook |
| One photo over two facing pages: `break-before: left` | porto |
| WebGL pictures, and vector drawings made by a script | brochure |
| A sheet of A3 among pages of A4 | brochure |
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

## Licences

The companies, people and figures in the documents are invented, except in `porto`, which is about the real city. The text of `vertical` is the start of a novel by Natsume
Soseki (1905), which is in the public domain. Its font is a part of Noto Serif CJK, and the other fonts are those in
`tests/features/fonts`, where their licences are too.

`brochure/three.min.js` is [three.js](https://threejs.org) 0.188.0, © 2010-2026 three.js authors, in one file for pages that are
opened from the disk. Its MIT licence is in [`brochure/LICENSE.three.txt`](brochure/LICENSE.three.txt). The pictures need WebGL. Without a graphics
card the browser makes them with its flag `--enable-unsafe-swiftshader`, which `main.go` sets. It is for documents that you trust.

The map in `porto/map.js` is made from data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The photos in `porto/photos` are from Wikimedia Commons. Each was cropped or
made smaller, and keeps the licence of its original, also in the PDF:

| File | Photo | Author, year | Licence |
|---|---|---|---|
| `ribeira-evening.jpg` | [2025-07-30 View from the Dom Luís I Bridge 3](https://commons.wikimedia.org/wiki/File:2025-07-30_View_from_the_Dom_Lu%C3%ADs_I_Bridge_3.jpg) | Alexkom000, 2025 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) |
| `ribeira.jpg` | [View of Ribeira (28)](https://commons.wikimedia.org/wiki/File:View_of_Ribeira_%2828%29.jpg) | Krzysztof Golik, 2020 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `bridge.jpg` | [2025-08-07 Dom Luís I Bridge 1](https://commons.wikimedia.org/wiki/File:2025-08-07_Dom_Lu%C3%ADs_I_Bridge_1.jpg) | Alexkom000, 2025 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) |
| `lane.jpg` | [Rua de Sant'Ana in Porto (1)](https://commons.wikimedia.org/wiki/File:Rua_de_Sant%27Ana_in_Porto_%281%29.jpg) | Krzysztof Golik, 2020 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `knocker.jpg` | [Door knocker in Porto 01](https://commons.wikimedia.org/wiki/File:Door_knocker_in_Porto_01.jpg) | Bernard Gagnon, 2025 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) |
| `trams.jpg` | [Tranvías no Porto](https://commons.wikimedia.org/wiki/File:Tranv%C3%ADas_no_Porto.jpg) | Bene Riobó, 2018 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `almas.jpg` | [Azulejo facade of the Capela das Almas in Porto (3)](https://commons.wikimedia.org/wiki/File:Azulejo_facade_of_the_Capela_das_Almas_in_Porto_%283%29.jpg) | Krzysztof Golik, 2020 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `sao-bento.jpg` | [Estación de tren São Bento, Oporto, Portugal, 2019-06-02, DD 05](https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_de_tren_S%C3%A3o_Bento,_Oporto,_Portugal,_2019-06-02,_DD_05.jpg) | Diego Delso, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `carriage.jpg` | [Porto April 2019-13](https://commons.wikimedia.org/wiki/File:Porto_April_2019-13.jpg) | Alvesgaspar, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `clerigos.jpg` | [Iglesia de los Clérigos, Oporto, Portugal, 2019-06-02, DD 03](https://commons.wikimedia.org/wiki/File:Iglesia_de_los_Cl%C3%A9rigos,_Oporto,_Portugal,_2019-06-02,_DD_03.jpg) | Diego Delso, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `tower.jpg` | [Porto April 2019-1](https://commons.wikimedia.org/wiki/File:Porto_April_2019-1.jpg) | Alvesgaspar, 2019 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `lello.jpg` | [Escadaria e vitral Livraria Lello](https://commons.wikimedia.org/wiki/File:Escadaria_e_vitral_Livraria_Lello.jpg) | Editor1906, 2021 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `barrels.jpg` | [Vila Nova de Gaia-Barriques de vins millésimés-20140910](https://commons.wikimedia.org/wiki/File:Vila_Nova_de_Gaia-Barriques_de_vins_mill%C3%A9sim%C3%A9s-20140910.jpg) | Daniel VILLAFRUELA, 2014 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `terraces.jpg` | [Alto Douro Vinhateiro - Zona de Pinhão (1)](https://commons.wikimedia.org/wiki/File:Alto_Douro_Vinhateiro_-_Zona_de_Pinh%C3%A3o_%281%29.jpg) | Concierge.2C, 2011 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| `autumn.jpg` | [Douro Vinhateiro no Outono](https://commons.wikimedia.org/wiki/File:Douro_Vinhateiro_no_Outono.jpg) | D.carvalho93, 2017 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `grapes.jpg` | [Douro wine grapes ripe for the harvest](https://commons.wikimedia.org/wiki/File:Douro_wine_grapes_ripe_for_the_harvest.jpg) | Rosino, 2010 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0) |
| `lighthouse.jpg` | [Felgueiras Lighthouse (37151296515)](https://commons.wikimedia.org/wiki/File:Felgueiras_Lighthouse_%2837151296515%29.jpg) | Deensel, 2017 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0) |
| `rocks.jpg` | [Praia do Castelo do Queijo (6)](https://commons.wikimedia.org/wiki/File:Praia_do_Castelo_do_Queijo_%286%29.jpg) | Krzysztof Golik, 2020 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0) |
| `gull.jpg` | [Gaviota patiamarilla (Larus michahellis), Oporto, Portugal, 2012-05-09, DD 02](https://commons.wikimedia.org/wiki/File:Gaviota_patiamarilla_%28Larus_michahellis%29,_Oporto,_Portugal,_2012-05-09,_DD_02.JPG) | Diego Delso, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| `francesinha.jpg` | [Francesinha at O Afonso (51706945083)](https://commons.wikimedia.org/wiki/File:Francesinha_at_O_Afonso_%2851706945083%29.jpg) | Bex Walton from London, England, 2021 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0) |
| `musica.jpg` | [Casa da Música au soleil couchant, 2026-12-10](https://commons.wikimedia.org/wiki/File:Casa_da_M%C3%BAsica_au_soleil_couchant,_2026-12-10.jpg) | Alex Sirac, 2026 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) |
| `funicular.jpg` | [Funicular dos Guindais, Oporto, Portugal, 2012-05-09, DD 01](https://commons.wikimedia.org/wiki/File:Funicular_dos_Guindais,_Oporto,_Portugal,_2012-05-09,_DD_01.JPG) | Diego Delso, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| `sunset.jpg` | [Vista de Oporto desde el puente D. Luis I, Portugal, 2012-05-09, DD 01](https://commons.wikimedia.org/wiki/File:Vista_de_Oporto_desde_el_puente_D._Luis_I,_Portugal,_2012-05-09,_DD_01.JPG) | Diego Delso, 2012 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
| `arrow.jpg` | [Freccia del cammino di santiago](https://commons.wikimedia.org/wiki/File:Freccia_del_cammino_di_santiago.JPG) | Aracuano, 2007 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0) |
