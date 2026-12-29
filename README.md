# zchromium

Chromium's `headless_shell` with CSS paged media: footnotes, running headers and more, so reports print without the
paged.js polyfill. Any DevTools driver works with it, such as [rod](https://github.com/go-rod/rod).

**State: prototype**, on Chromium 159.0.8154.112. Not for production. [`FEATURES.md`](FEATURES.md) lists the features: all of
paged.js, and what reports need beyond it. [`COMPATIBILITY.md`](COMPATIBILITY.md) compares them with Chromium and with paged.js.

What it adds:

- Footnotes: calls, markers, `@footnote`, `footnote-policy`, `footnote-display`, numbers per page
- `string-set`, `string()`, `position: running()`, `element()`
- `:nth()`, `:nth(2 of name)`, `:blank` and `name:first` pages; `break-before: left`, `right`, `recto`, `verso`
- `counter(page)` in the text, `counter-reset: page`, `target-counter()`, `target-text()`
- `bleed`, `marks`, the background of `html` over the margins
- Templates made for paged.js, with `standin/paged.polyfill.js` in the place of its script
- `bookmark-level` and `bookmark-label`, with the print option `generateDocumentOutline`
- Indexes with page numbers, by the `pagelayout` event (see `FEATURES.md`)

Known limits: text with `blur()` or `drop-shadow()` becomes an image, and scripts do not know the number of pages before
printing.

**To write templates, read [`AGENTS.md`](AGENTS.md)**: how each feature is written, how to look at the result with `scripts/preview.sh`,
and what goes wrong. It is for AI agents and for people.

[`examples/`](examples/README.md) has eighteen documents that show all of this, with their PDFs, and a program that prints them.

## Use from Go

```go
l, err := zchromium.NewLauncher(ctx) // a *launcher.Launcher of rod; all its options still work
browser := rod.New().ControlURL(l.MustLaunch()).MustConnect()
pdf, err := zchromium.PDF(browser.MustPage(url), nil)
```

The first call downloads the browser into the cache folder of rod, and checks its SHA-256. `ZCHROMIUM_BIN` names a browser
to use instead, `ZCHROMIUM_URL` another place for the archive. `PDF` waits for fonts, images and the stand-in for paged.js.
`Supported(page)` tells whether the browser prints paged media. Where Linux does not let
the browser make its sandbox (Ubuntu 23.10 and later), add an AppArmor profile for it, or use `NoSandbox(true)` of rod
for documents that you trust. Linux x86-64 only. **No archive is published yet**, so set one of the two variables.

## Use from the command line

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

`args.gn` turns link-time optimisation, control-flow integrity and profile-guided optimisation off, so that it builds in
8 GB of memory. Turn them on before a release.

## Tests

`tests/battery` has a small example for every feature, with what each of its pages must show. Run it after each change:

```sh
cd tests/print && ZCHROMIUM_BIN=PATH go test .
```

`ZCHROMIUM_BIN=PATH go test .` tests the Go package. `tests/reports` prints the example reports of zipreport-go with
paged.js and with zchromium.

`tests/footnotes/gen.py DIR` writes HTML files; print each to a PDF of the same name in `DIR`, then
`tests/footnotes/check.py DIR` reports notes on the wrong page, lost text and lines printed twice.
