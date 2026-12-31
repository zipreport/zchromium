<div align="center">

# zchromium

**Chromium that prints books, reports and magazines: CSS paged media in the engine, without a polyfill.**

[![Chromium 160](https://img.shields.io/badge/Chromium-160.0.8195.91-4285F4?logo=googlechrome&logoColor=white)](CHROMIUM_VERSION)
[![Go Reference](https://pkg.go.dev/badge/github.com/zipreport/zchromium.svg)](https://pkg.go.dev/github.com/zipreport/zchromium)
[![Platform](https://img.shields.io/badge/platform-Linux%20x86--64-555)](#build)
[![Features](https://img.shields.io/badge/paged%20media-117%20features-2ea44f)](FEATURES.md)
[![Release](https://img.shields.io/github/v/release/zipreport/zchromium?label=release&color=e85d14)](https://github.com/zipreport/zchromium/releases)
[![Licence](https://img.shields.io/badge/licence-BSD--3--Clause-blue)](LICENSE)

[Examples](#examples) · [Quick start](#quick-start) · [Features](#features) · [Command line](#use-from-the-command-line) · [Making templates](AGENTS.md) · [Compatibility](COMPATIBILITY.md)

<a href="examples/pdf/brochure.pdf"><img src="examples/preview/brochure-exploded.jpg" width="49%" alt="A page of a brochure: a drone taken apart, with numbers at its parts"></a>
<a href="examples/pdf/porto.pdf"><img src="examples/preview/porto-tiles.jpg" width="49%" alt="Two pages of a magazine about Porto: a chapel with blue tiles, and an article"></a>

</div>

zchromium is Chromium's `headless_shell` with a series of patches. It has footnotes, running headers, page numbers in the text,
contents, bookmarks, bleed and crop marks, written in the CSS of the W3C. What you print today with Chromium and
[paged.js](https://pagedjs.org) prints without the polyfill. Any DevTools driver works with it, such as [rod](https://github.com/go-rod/rod).

## Examples

### Premium examples

Two documents that show how far one HTML file can go.

<table>
<tr>
<td width="45%"><a href="examples/pdf/brochure.pdf"><img src="examples/preview/brochure-drawing.png" alt="A technical drawing of the drone on a sheet of A3"></a></td>
<td><b>Product brochure</b> · <a href="examples/pdf/brochure.pdf">PDF</a> · <a href="examples/brochure/index.html">source</a><br><br>
A drone, modelled in code with three.js. The same model gives the 3D pictures, the exploded view, a motor cut open, and a drawing on A3 with vector lines and dimensions. The curves of its flight are calculated in the page.</td>
</tr>
<tr>
<td><a href="examples/pdf/porto.pdf"><img src="examples/preview/porto-spread.jpg" alt="One photo of the riverside of Porto over two facing pages"></a></td>
<td><b>Travel magazine about Porto</b> · <a href="examples/pdf/porto.pdf">PDF</a> · <a href="examples/porto/index.html">source</a><br><br>
28 pages: photos over two pages, columns, notes, a map from OpenStreetMap data, a chart, and a credit with licence at each photo.</td>
</tr>
</table>

### And sixteen more

<a href="examples/pdf/quarterly-results.pdf"><img src="examples/preview/quarterly-results.png" width="19%" alt="Quarterly results"></a>
<a href="examples/pdf/report.pdf"><img src="examples/preview/report.png" width="19%" alt="Annual report"></a>
<a href="examples/pdf/textbook.pdf"><img src="examples/preview/textbook.png" width="19%" alt="Textbook"></a>
<a href="examples/pdf/magazine.pdf"><img src="examples/preview/magazine.jpg" width="19%" alt="Magazine"></a>
<a href="examples/pdf/cookbook.pdf"><img src="examples/preview/cookbook.jpg" width="19%" alt="Cookbook"></a>

[Annual report](examples/pdf/report.pdf) · [quarterly results](examples/pdf/quarterly-results.pdf) · [board papers](examples/pdf/board-pack.pdf) · [audit report](examples/pdf/audit-report.pdf) ·
[invoice](examples/pdf/invoice.pdf) · [book](examples/pdf/book.pdf) · [textbook](examples/pdf/textbook.pdf) · [cookbook](examples/pdf/cookbook.pdf) · [magazine](examples/pdf/magazine.pdf) ·
[flyer with crop marks](examples/pdf/flyer.pdf) · [Japanese in vertical lines](examples/pdf/vertical.pdf) · [**all examples, with their sources**](examples/README.md)

<sub>Photos of Porto: Krzysztof Golik (chapel, riverside; CC BY-SA 4.0) and Diego Delso (station; CC BY-SA 4.0), cropped. [All credits and licences](examples/README.md#licences).</sub>

## Get it

| | |
|---|---|
| **With Go** | Nothing to do: `zchromium.NewLauncher` downloads the browser once and checks its SHA-256 |
| **On the command line** | `go install github.com/zipreport/zchromium/cmd/zchromium@latest`, then `zchromium report.html report.pdf` |
| **For anything else** | Take the archive for Linux x86-64 from the [releases](https://github.com/zipreport/zchromium/releases), and run `headless_shell` from it |

The browser is built with the optimisation and hardening of a Chromium release (link-time and profile-guided optimisation, control-flow
integrity), by [a public workflow](.github/workflows/release.yml), from the patches in this repository, and is published only
when its tests pass.

From Chromium 160 on, each release has a list of its components in SPDX (SBOM), for the browser and for the Go package, and a
signed proof of where it was built. To check that an archive comes from this repository:

```sh
gh attestation verify zchromium-*-linux-x64.tar.gz --repo zipreport/zchromium
```

For security, watch the version of Chromium first: its fixes are published for the browser as a whole, and a scanner knows
only some of the components.

A bare server or container needs some system libraries, and fonts. On Debian 13 and Ubuntu 24.04:

```sh
apt-get install fontconfig fonts-liberation libnss3 libatk-bridge2.0-0t64 libdbus-1-3 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libxkbcommon0 libasound2t64
```

zchromium is young: print your own documents with it and look at them before you depend on it. Known limits: text with
`blur()` or `drop-shadow()` becomes an image, and scripts do not know the number of pages before printing.

## Quick start

```html
<!DOCTYPE html>
<style>
  @page {
    size: A5; margin: 20mm;
    @top-left { content: string(title); }
    @bottom-right { content: counter(page) " / " counter(pages); }
  }
  h1    { string-set: title content(); break-before: page; }
  .note { float: footnote; }
  .toc a::after { content: leader(dotted) target-counter(attr(href), page); }
</style>
<nav class="toc"><a href="#one">Chapter one</a></nav>
<h1 id="one">Chapter one</h1>
<p>It has a note.<span class="note">At the foot of the page.</span></p>
```

```sh
headless_shell --no-pdf-header-footer --print-to-pdf=out.pdf file:///path/page.html
```

**To write templates, read [`AGENTS.md`](AGENTS.md)**: how each feature is written, how to look at the result with
`scripts/preview.sh`, and what goes wrong. It is for AI agents and for people.

## Features

| Area | What works |
|---|---|
| **Pages** | `size` of any kind in one file, named pages, `:nth()`, `:nth(2 of name)`, `:blank`, `name:first`, `break-before: left`, `right`, `recto`, `verso` |
| **Headers and footers** | The sixteen margin boxes, `string-set` and `string()`, `position: running()` and `element()` |
| **Numbers and references** | `counter(page)` in the text, new starts, `target-counter()`, `target-text()`, `leader()` |
| **Footnotes** | Calls, markers, `@footnote`, `footnote-policy`, `footnote-display`, numbers for each page |
| **For the printer** | `bleed`, `marks`, backgrounds over the margins |
| **PDF** | Bookmarks with `bookmark-level` and `bookmark-label`, tags, links, text that stays text |
| **Scripts** | The event `pagelayout` gives the page of each element, for indexes and sums |
| **paged.js** | Its templates print with `standin/paged.polyfill.js` in the place of its script |

[`FEATURES.md`](FEATURES.md) has all of them, with their limits. [`COMPATIBILITY.md`](COMPATIBILITY.md) compares Chromium, Chromium with paged.js, and zchromium.

## Use from Go

```go
l, err := zchromium.NewLauncher(ctx) // a *launcher.Launcher of rod; all its options still work
browser := rod.New().ControlURL(l.MustLaunch()).MustConnect()
pdf, err := zchromium.PDF(browser.MustPage(url), nil)
```

- `ZCHROMIUM_BIN` names another browser to use, and `ZCHROMIUM_URL` another place to download the same archive from.
- `PDF` waits for fonts, images and the stand-in for paged.js. `Supported(page)` tells whether the browser prints paged media.
- Where Linux does not let the browser make its sandbox (Ubuntu 23.10 and later), add an AppArmor profile for it, or use
  `NoSandbox(true)` of rod for documents that you trust.

## Use from the command line

```sh
go install github.com/zipreport/zchromium/cmd/zchromium@latest
zchromium report.html report.pdf
```

The page is a file or an address, and `-` as the second name writes to the standard output. The first call downloads the browser.
The PDF has bookmarks and tags. Errors of scripts and missing pictures are reported. [Its manual](cmd/zchromium/README.md) has the rest: waiting for scripts,
messages and exit codes, the sandbox, containers.

| Flag | What it does |
|---|---|
| `-wait window.done` | Waits until this JavaScript is true, for scripts that work after the page has loaded |
| `-timeout 1m` | How long the page may take |
| `-dpi 300` | See "Resolution" below |
| `-webgl` | WebGL without a graphics card, for documents that you trust |
| `-no-sandbox` | Where Linux does not allow the sandbox, for documents that you trust |

### Without Go

The browser prints by itself too:

```sh
headless_shell --no-pdf-header-footer --print-to-pdf=out.pdf file:///path/page.html
```

The address can also be `https://`. The size of the paper and the margins come from `@page`.

| Switch | What it does |
|---|---|
| `--no-pdf-header-footer` | Leaves out the date, title and address that Chromium prints in the margins |
| `--generate-pdf-document-outline` | Adds the bookmarks |
| `--virtual-time-budget=10000` | Waits for scripts that work after the page has loaded, up to 10 seconds of their time |
| `--pdf-raster-dpi=150` | See "Resolution" below |
| `--enable-unsafe-swiftshader` | WebGL without a graphics card, for documents that you trust |
| `--no-sandbox` | Where Linux does not allow the sandbox, for documents that you trust |

Each call starts a browser. For many documents, use Go or another DevTools driver, which keeps one open.

It is not a browser to surf with: `headless_shell` has no window.

## Resolution

Text, lines and gradients have no resolution, and pictures keep their own pixels. Only blurred shadows and `blur()` become
images, with 300 dots per inch. Change that before the launch:

```go
l.Set("pdf-raster-dpi", "150") // 72 to 1200
```

It holds for all the documents of this browser. See "Resolution" in [`FEATURES.md`](FEATURES.md#resolution).

## Build

Linux x86-64, with about 60 GB of disk. `WORK` holds the checkout.

```sh
docker build -t zchromium-build .
scripts/fetch.sh WORK
docker run --rm --network none -v WORK:/work -v $PWD:/zchromium zchromium-build /zchromium/scripts/build.sh /work/src
docker run --rm --network none -v WORK:/work -v $PWD:/zchromium zchromium-build /zchromium/scripts/package.sh /work/src /zchromium
```

`args.gn` has the settings of a release, which want 16 GB of memory. `FAST=1` (`docker run -e FAST=1 ...`) leaves out the slow optimisations:
enough to work on the patches, and it fits in 8 GB.

**To publish a build:** raise the number of `release` in `download.go`, run the workflow *release* with that tag, then put
the SHA-256 that it reports in `download.go`. With the number of an earlier run,
it publishes what that run built and does not build again. Do not change `.github/workflows`
on `main` while it runs: GitHub can then refuse to publish.

## Tests

`tests/battery` has a small example for every feature, with what each of its pages must show. Run it after each change:

```sh
cd tests/print && ZCHROMIUM_BIN=PATH go test .
```

`ZCHROMIUM_BIN=PATH go test .` tests the Go package. `tests/reports` prints the example reports of zipreport-go with
paged.js and with zchromium.

`tests/footnotes/gen.py DIR` writes HTML files; print each to a PDF of the same name in `DIR`, then
`tests/footnotes/check.py DIR` reports notes on the wrong page, lost text and lines printed twice.

## Security updates

Chromium gets security fixes nearly every week, and an old browser is a risk for whoever prints pages of others. So:

1. The workflow [*update*](.github/workflows/update.yml) looks every day for a new stable Chromium. It moves the patches to it, opens a pull
   request, and starts a build with the tests. When a patch does not fit, it opens an issue with the names of the files.
2. When the build is green, a person runs *release* with the new tag and the number of that build, puts the SHA-256 in
   `download.go`, merges, and tags a new version of the Go package.

A program gets the new browser when it takes the new version of the Go package: `go get -u github.com/zipreport/zchromium`.

`scripts/update.sh VERSION` does the first step by hand, without a checkout of Chromium. GitHub stops the daily look after 60 days
without a change in the repository, and says so by mail.

## Licence

[BSD-3-Clause](LICENSE), with these exceptions:

- A patch keeps the licence of the Chromium file that it changes. Most are BSD-3-Clause; some files of Blink are LGPL 2 or later.
- The photos, the map data, three.js and the fonts keep their own: see [the examples](examples/README.md#licences) and `tests/features/fonts`.

zchromium is an independent project. It is not made or endorsed by Google or by the authors of Chromium or paged.js.
