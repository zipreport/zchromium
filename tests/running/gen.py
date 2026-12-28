"""Write the HTML documents for the running header tests: gen.py DIR"""
import os, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
P = ''.join(f'<p>text {i} of the body, which goes on for a while so that the pages fill up.</p>' for i in range(700))
BASE = 'html{font:11pt/14pt sans-serif}body{margin:0}p{margin:0 0 6pt}@page{size:A5;margin:22mm 15mm}'
FLEX = '.h{position:running(head);display:flex;justify-content:space-between;border-bottom:1px solid #c00}'
FH = '<div class="h"><span>HEADL</span><span>HEADR</span></div>'
DOCS = {
    # name: (style, body)
    'long': ('.h{position:running(head)}@page{@top-center{content:element(head)}}', '<div class="h">HEADL HEADR</div>' + P),
    'flex': (FLEX + '@page{@top-center{content:element(head);width:100%}}', FH + P),
    'widths': (FLEX + '@page{@top-center{content:element(head);width:100%}}@page wide{size:A5 landscape}.w{page:wide}',
               FH + P[:9000] + f'<div class="w">{P[:9000]}</div>' + P[:9000] + f'<div class="w">{P[:9000]}</div>'),
    'widths-pages': (FLEX + '@page{@top-center{content:element(head);width:100%}@bottom-center{content:"P" counter(page) "/" counter(pages)}}'
                     '@page wide{size:A5 landscape}.w{page:wide}',
                     FH + f'<div class="w">{P[:9000]}</div>' + P[:9000] + f'<div class="w">{P[:9000]}</div>'),
    'layers': ('.h{position:running(head);position:running(head)}.r{position:relative;top:2px}.o{opacity:.5}.a{position:absolute;right:0;top:0}'
               '@page{@top-center{content:element(head);width:100%}}',
               '<div class="h"><span class="r">HEADL</span> <span class="o">half</span><span class="a">HEADR</span></div>' + P),
    'twice': ('.h{position:running(head)}@page{@top-left{content:element(head)}@bottom-right{content:element(head)}}',
              '<div class="h">HEADL HEADR</div>' + P),
    'table': ('.h{position:running(head);width:100%}.h td{border:1px solid #000}@page{@top-center{content:element(head);width:100%}}',
              '<table class="h"><tr><td>HEADL</td><td>HEADR</td></tr></table>' + P),
    'notes': (FLEX + '@page{@top-center{content:element(head);width:100%}}.n{float:footnote}',
              FH + P.replace('while', 'while<span class="n">a note</span>', 40)),
    'fixed': (FLEX + '@page{@top-center{content:element(head);width:100%}}.f{position:fixed;bottom:0;right:0}',
              FH + '<div class="f">FIXED</div>' + P),
    'inline': ('.s{string-set:s content()}.b{string-set:b content(before) "|" content(after) "|" content(first-letter)}.b::before{content:"BEF"}.b::after{content:"AFT"}'
               '@page{@top-left{content:string(s)}@top-right{content:string(b)}}',
               '<p>one <b class="s">HEADL</b> <span style="display:inline-block"><i class="b">Xyz</i></span></p>' + P),
    'unused': (FLEX, FH + P),
}
for name, (style, body) in DOCS.items():
    with open(f'{out}/{name}.html', 'w') as f:
        f.write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{name}</title><style>{BASE}{style}</style>{body}</html>')
