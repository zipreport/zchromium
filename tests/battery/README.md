# Test battery

Small documents, one for each feature and for each way to write it. Each says what **every** page must show, so that a
fault on a later page is found too. They take about ten seconds.

```sh
cd tests/print
ZCHROMIUM_BIN=PATH go test .                                # all of them
ZCHROMIUM_BIN=PATH go test -run 'Battery/selectors' -v .    # one file, also with what is known to fail
```

The documents and their PDFs are then in `out/battery`. The programs of poppler must be installed.

## An example

```
# the colour of a named page only
covers: Background colour, border, padding on `@page`
<style>@page a { background: #ffff00; }</style>
<p>one</p><p class="a">two</p>
--
1: one
2: two
color 2: 5 5 ffff00
```

`base.html` comes before each document: a page of 100 x 100 mm with margins of 20 mm and lines of 5 mm. `.n` starts a new
page, and `.a` and `.b` have pages of these names.

- `covers:` names a row of [COMPATIBILITY.md](../../COMPATIBILITY.md). The test fails when a row with "yes" or "partly" for
  zchromium has no example.
- `known:` marks an example that fails today, with its issue or the reason. The test fails when it starts to work, so that
  the line is taken away.

Write what must come out from the specification, before you print. To copy what came out would also copy the faults.

## What can be checked

Lengths are in mm, from the top left corner of the sheet.

| Line | Meaning |
|---|---|
| `1: text` | All the text of page 1, margin boxes too. The PDF must have as many pages as the last of these lines |
| `1~ regexp` | The same, as a regular expression |
| `size 1: 100 100` | Width and height |
| `at 1: word 20 20.5` | Left and top edge of a word. `right` is its right edge and its top |
| `color 1: 5 5 ff0000` | The colour of a point |
| `ink 1: 0 8 9 4` | Something dark is in the area: left, top, width, height. `blank` is the opposite |
| `link 1: word 3` | A link, and its page or address |
| `outline: 1 One 1 \| 2 Two 2` | The bookmarks: level, text, page |
| `tags: regexp` | The tags of the PDF |
| `font: name` | The font is in the file, and all fonts are embedded |
| `raw 1: text` | The text in the order of the file |
