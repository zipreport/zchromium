"""Write the HTML documents for the tests of page selectors, breaks and bleed: gen.py DIR"""
import os, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
BASE = ('html{font:11pt/14pt sans-serif}body{margin:0}p{margin:0 0 6pt}@page{size:A5;margin:20mm 15mm;'
        '@bottom-center{content:"PAGE" counter(page) "/" counter(pages)}}'
        '@page:left{@bottom-left{content:"LEFT"}}@page:right{@bottom-right{content:"RIGHT"}}@page:blank{@top-center{content:"BLANK"}}')
text = lambda n, k='text': ''.join(f'<p>{k} {i} which goes on for a while so that the pages fill up.</p>' for i in range(n))
sections = lambda css, sizes: (css, ''.join(f'<section><h2>SEC{i}.</h2>{text(n)}</section>' for i, n in enumerate(sizes)))
SIZES = [3, 40, 3, 3, 60, 3, 25, 3, 3]
NOTE = '<span style="float:footnote">NOTE ' + 'long note text ' * 400 + 'NOTEEND</span>'
DOCS = {
    'right': sections('section{break-before:right}', SIZES),
    'left': sections('section{break-before:left}', SIZES),
    'recto-after': sections('section{break-after:recto}', SIZES),
    'verso-inner': sections('h2{break-before:verso}', SIZES),
    'rtl-recto': sections('html{direction:rtl}section{break-before:recto}', SIZES),
    'always': sections('section{break-after:always}', SIZES),
    'right-notes': ('section{break-before:right}', f'<section><h2>SEC0.</h2><p>call{NOTE}</p></section><section><h2>SEC1.</h2></section><section><h2>SEC2.</h2></section>'),
    'right-many': sections('section{break-before:right}', [1] * 60),
    # Breaks of grid items, of a block in an inline element and of a table row, and after content that cannot be split.
    'right-kinds': ('.r{break-before:right}',
                    f'<div style="display:grid;grid-template-columns:1fr 1fr"><div>text</div><div>text</div><h2 class="r">SEC0.</h2><div>text</div></div>'
                    f'<span>text<div class="r">SEC1.</div>text</span><table><tr><td>text<tr class="r"><td>SEC2.</table>'
                    f'<div style="contain:size;height:400mm">text</div><div class="r">SEC3.</div>'),
    'group': ('.c{page:c;break-before:page}@page c{@top-left{content:"CHAPTER"}}@page c:first{@top-left{content:"OPENING"}}',
              text(3) + ''.join(f'<section class="c"><h2>SEC{i}.</h2>{text(n)}</section>' for i, n in enumerate(SIZES))),
    'group-toc': ('section{break-before:right}.t a::after{content:"=" target-counter(attr(href),page) "."}',
                  '<div class="t">' + ''.join(f'<p><a href="#s{i}">TOC{i}</a></p>' for i in range(9)) + '</div>' +
                  ''.join(f'<section><h2 id="s{i}">SEC{i}.</h2>{text(n)}</section>' for i, n in enumerate(SIZES))),
    'caption': ('caption{padding:3pt}thead{break-inside:avoid}',
                ''.join(f'{text(n % 7 + 1)}<table><caption>CAPTION{n}.</caption><thead><tr><th>head</thead><tr><td>ROW{n}.' + '<tr><td>more' * 6 + '</table>' for n in range(40))),
    'caption-bottom': ('caption{padding:3pt;caption-side:bottom}',
                       ''.join(f'{text(n % 7 + 1)}<table><caption>CAPTION{n}.</caption>' + '<tr><td>more' * 6 + f'<tr><td>ROW{n}.</table>' for n in range(40))),
    'bleed': ('@page{bleed:5mm;marks:crop cross}h2{break-before:page}h2:first-child{break-before:auto}.b{height:10mm;background:#0050c8;margin:-25mm -20mm 5mm}.e{position:absolute;left:-20mm;right:-20mm;height:10mm;background:#c80000}',
              ''.join(f'<h2 style="margin:0">SEC{i}.</h2><div class="b" style="margin-top:-31mm"></div>{text(3)}' if i % 2 else f'<h2 style="margin:0">SEC{i}.</h2>{text(45)}' for i in range(8))),
    # Images of pages that are not the first one, also in a margin box. The image of a page fills its sheet.
    'images': ('@page c{margin:0;bleed:5mm;background:url(red.svg) bottom/cover no-repeat}@page :left{background:url(green.svg) 0 0/20mm 20mm no-repeat}'
               '@page :nth(3){@top-right-corner{content:url(blue.svg)}}.c{page:c}',
               f'<p>text</p><p style="break-before:page">text</p><p style="break-before:page">text</p><div class="c">text</div>'),
    'bleed-sides': ('@page:left{bleed:3mm 0 3mm 3mm}@page:right{bleed:3mm 3mm 3mm 0}', text(100)),
}
for name, (style, body) in DOCS.items():
    with open(f'{out}/{name}.html', 'w') as f:
        f.write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{name}</title><style>{BASE}{style}</style>{body}</html>')
for name, colour in ('red', '#c80000'), ('green', '#00c800'), ('blue', '#0000c8'):
    with open(f'{out}/{name}.svg', 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20"><rect width="40" height="20" fill="{colour}"/></svg>')
