# zchromium

Chromium's `headless_shell` with CSS paged media: footnotes, running headers and more, so reports print without the
paged.js polyfill. Any DevTools driver works with it, such as [rod](https://github.com/go-rod/rod).

**State: prototype.** Not for production. The plan is in `plans/001-zchromium.md`; `FEATURES.md` lists
everything it must do: all of paged.js, and what reports need beyond it.

| Works | Missing |
|---|---|
| Footnotes: calls, markers, `@footnote`, `footnote-policy`, `footnote-display`, numbers per page | |
| `string-set`, `string()`, `position: running()`, `element()` | |
| `:nth()`, `:nth(2 of name)`, `:blank` and `name:first` pages; `break-before: left`, `right`, `recto`, `verso` | |
| `counter(page)` in the text, `counter-reset: page`, `target-counter()`, `target-text()` | |
| `bleed`, `marks`, the background of `html` over the margins | |
| Templates made for paged.js, with `standin/paged.polyfill.js` in the place of its script | the number of pages before printing |
| `bookmark-level` and `bookmark-label`, with the print option `generateDocumentOutline` | |
| Indexes with page numbers, by the `pagelayout` event (see `FEATURES.md`) | |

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
for documents that you trust. Linux x86-64 only.
**No archive is published yet**, so set
one of the two.

### Resolution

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
