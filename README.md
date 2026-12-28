# zchromium

Chromium's `headless_shell` with CSS paged media: footnotes, running headers and more, so reports print without the
paged.js polyfill. Any DevTools driver works with it, such as [rod](https://github.com/go-rod/rod).

**State: prototype.** Not for production. The plan is in `plans/001-zchromium.md`; `FEATURES.md` lists
everything it must do: all of paged.js and all of ZWebKitGTK.

| Works | Missing |
|---|---|
| Footnotes: calls, markers, `@footnote`, `footnote-policy`, `footnote-display`, numbers per page | |
| `string-set`, `string()`, `position: running()`, `element()` | `counter()` in `string-set` |
| `:nth()` pages | page numbers in the text, `target-counter()`, `:blank` |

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

`tests/footnotes/gen.py DIR` writes HTML files; print each to a PDF of the same name in `DIR`, then
`tests/footnotes/check.py DIR` reports notes on the wrong page, lost text and lines printed twice.
