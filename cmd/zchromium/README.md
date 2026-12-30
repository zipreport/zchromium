# zchromium, the command

Converts an HTML page to PDF, with all that zchromium knows of CSS paged media: footnotes, running headers, page numbers,
contents, bookmarks. For Linux x86-64.

```sh
zchromium [flags] PAGE OUT.pdf
```

## Install

```sh
go install github.com/zipreport/zchromium/cmd/zchromium@latest
```

The first call downloads the browser to `~/.cache/rod/browser` and checks its SHA-256. On a bare server or container,
install [the system libraries](../../README.md#get-it) that it needs.

## Use

```sh
zchromium report.html report.pdf                       # a file
zchromium https://example.com/ page.pdf                # an address
zchromium report.html - | lp                           # to the standard output
zchromium -wait window.done report.html report.pdf     # when a script says that it is ready
for f in *.html; do zchromium "$f" "${f%.html}.pdf"; done
```

Flags come before the names.

| Flag | Default | What it does |
|---|---|---|
| `-wait EXPRESSION` | | Waits until this JavaScript expression is true |
| `-timeout DURATION` | `1m` | How long the page may take, such as `30s` or `5m`. The download of the browser does not count |
| `-dpi N` | `300` | Resolution of what cannot stay a vector, such as blurred shadows: 72 to 1200. Text, lines and photos do not change |
| `-webgl` | off | WebGL without a graphics card, for pages that you trust |
| `-no-sandbox` | off | Turns the sandbox of the browser off, for pages that you trust: see [below](#the-sandbox) |
| `-version` | | Prints the version of Chromium |

The size of the paper and the margins are not flags. They are in the style sheet of the page:

```css
@page { size: A4; margin: 20mm; @bottom-center { content: counter(page) " / " counter(pages); } }
```

Backgrounds are printed, headings become bookmarks, and the PDF has tags for screen readers. [`AGENTS.md`](../../AGENTS.md)
tells how to write a page for print.

## When it prints

It prints when the page, its pictures and its fonts are loaded, and when the
[stand-in for paged.js](../../FEATURES.md#the-script-api-of-pagedjs) is done, if the page has it. It does not know about other work that
goes on after that: a `fetch`, a timer, a chart that is still drawing. Let the page say when it is done, and wait for it:

```html
<script>
  fetch('data.json').then(r => r.json()).then(data => { draw(data); window.done = true; });
</script>
```

```sh
zchromium -wait window.done http://localhost:8000/report.html report.pdf
```

A page from a file cannot `fetch` other files. Serve it (`python3 -m http.server`), or put the data in a script.

## Messages and errors

Messages go to the standard error. These do not stop the PDF:

| Message | Meaning |
|---|---|
| `script error: ...` | A script of the page failed; what it had to make can be missing |
| `missing picture: ...` | A picture did not load |

| Exit code | Meaning |
|---|---|
| 0 | The PDF is written |
| 1 | It is not: no such file, no answer or an error from the server (400 and above), not ready in time, or the browser did not start |
| 2 | Wrong flags or names |

An old PDF of the same name stays when there is an error.

## Settings from the environment

| Variable | What it does |
|---|---|
| `ZCHROMIUM_BIN` | The browser to use, instead of a download: the path of `headless_shell` |
| `ZCHROMIUM_URL` | Another place to download the same archive from. The SHA-256 must be the same |
| `HTTPS_PROXY` | The proxy for the download |

## The sandbox

The sandbox keeps a harmful page away from your system. Ubuntu 23.10 and later do not let a program make it without a
profile, and it does not work for root. The error is then `No usable sandbox!` or `Running as root without --no-sandbox is not supported`.

- For pages that you wrote yourself, use `-no-sandbox`.
- For pages of others, keep it: run as a normal user, and on Ubuntu give the browser an AppArmor profile, `/etc/apparmor.d/zchromium`:

  ```
  abi <abi/4.0>,
  include <tunables/global>
  profile zchromium @{HOME}/.cache/rod/browser/*/headless_shell flags=(unconfined) {
    userns,
  }
  ```

  Load it with `sudo apparmor_parser -r /etc/apparmor.d/zchromium`.

A page can also read what your computer can reach: other servers in your network, and, for a page from a file, pictures from your disk.
Do not convert pages of strangers on a machine that matters.

## In a container

```dockerfile
FROM golang:1.25-trixie AS build
RUN CGO_ENABLED=0 go install github.com/zipreport/zchromium/cmd/zchromium@latest

FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates fontconfig fonts-liberation libnss3 \
    libatk-bridge2.0-0t64 libdbus-1-3 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libxkbcommon0 libasound2t64 && rm -rf /var/lib/apt/lists/*
COPY --from=build /go/bin/zchromium /usr/local/bin/
# Downloads the browser into the image.
RUN echo x > /tmp/x.html && zchromium -no-sandbox /tmp/x.html /dev/null
ENTRYPOINT ["zchromium", "-no-sandbox"]
```

```sh
docker run --rm -v "$PWD:/data" -w /data my-zchromium report.html report.pdf
```

A slim image has no fonts but those that you install, and without `fontconfig` it takes the wrong one of them. With another font the lines and pages come out otherwise than on your machine.

## Many documents

Each call starts a browser, which takes most of a second. To make many PDFs, use [the Go package](../../README.md#use-from-go), which keeps one open.
