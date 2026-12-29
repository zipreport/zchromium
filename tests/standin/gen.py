"""Writes the documents that test standin/paged.polyfill.js. Usage: gen.py DIR"""
import os
import shutil
import sys

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
source = os.path.join(here, '../../standin/paged.polyfill.js')
shutil.copy(source, f'{out}/paged.polyfill.js')
shutil.copy(source, f'{out}/paged.js')

AUTO = '<script src="paged.polyfill.js"></script>'
A5 = '''<style>@page{size:A5;margin:20mm;@bottom-center{content:"PAGE" counter(page) "/" counter(pages)}}
section{break-before:page} #toc a::after{content:" at " target-counter(attr(href), page)}</style>'''
SECTIONS = ''.join(f'<section><h2>Chapter{i}</h2>' + '<p>text of the chapter</p>' * 40 + '</section>' for i in range(5))
CONFIG = 'window.PagedConfig = {...window.PagedConfig, %s};'

DOCS = {
    # What the ZipReport templates do.
    'toc': AUTO + A5 + f'''<body><div id="toc"></div>{SECTIONS}<script>
class handlers extends Paged.Handler {{
  constructor(chunker, polisher, caller) {{ super(chunker, polisher, caller); }}
  beforeParsed(content) {{
    content.querySelectorAll('h2').forEach((h, i) => {{
      h.id = 'title-' + i;
      const li = document.createElement('p');
      li.innerHTML = `<a href="#${{h.id}}">${{h.innerHTML}}</a>`;
      content.getElementById('toc').append(li);
    }});
  }}
  afterPreview(pages) {{ document.body.append('SIGNAL ' + document.querySelectorAll('#toc a').length); }}
}}
Paged.registerHandlers(handlers);</script>''',
    # The order of the hooks, each waited for.
    'order': f'''<script>window.log = []; const wait = async n => {{ await new Promise(r => setTimeout(r, 30)); log.push(n); }};
{CONFIG % "before: () => wait('before')"}</script>{AUTO}{A5}<script>
class All extends Paged.Handler {{
  beforeParsed(c) {{ return wait('beforeParsed:' + c.nodeType); }}
  filter(c) {{ c.querySelector('.drop').remove(); log.push('filter'); }}
  afterParsed(c) {{ return wait('afterParsed:' + c.textContent.trim()); }}
  afterRendered(p, c) {{ return wait('afterRendered:' + (c === this.chunker)); }}
  afterPreview() {{ log.push('afterPreview'); document.body.append('ORDER ' + log.join(' ')); }}
}}
Paged.registerHandlers(All);</script><body><i>kept</i><b class="drop">DROPPED</b>''',
    # Started by hand, from the file that does not start by itself.
    'manual': '''<script src="paged.js"></script><style>.own{display:none}</style><body><div id="to"></div><script>
window.pagedDone = false;
new Paged.Previewer().preview('<p class="own">HIDDEN</p><h1>FROMSTRING</h1>', ['extra.css', {'x.css': 'h1::after{content:" STYLED"}'}],
  document.getElementById('to')).then(flow => { document.body.append('RESOLVED ' + (flow.source !== undefined)); window.pagedDone = true; });</script>''',
    # `auto: false`, with an element of the document as the content.
    'config': f'''<script>{CONFIG % "auto: false"}</script>{AUTO}{A5}<body><template id="t"><p>FROMTEMPLATE</p></template><script>
const after = PagedConfig.after;
PagedConfig.after = async done => {{ await new Paged.Previewer().preview(document.getElementById('t').content);
  document.body.append('DONE ' + done); after(); }};</script>''',
    # Letter, margins of one inch, no margin on the body.
    'defaults': AUTO + '<body><p style="margin:0">CORNER</p>',
    # Rules of the document win, also those in a layer that come before the script.
    'own-page': '<style>@layer mine{@page{size:A5;margin:10mm}}body{margin:10mm}</style>' + AUTO + '<body><p style="margin:0">CORNER</p>',
    # Nodes stay the same: a canvas keeps its drawing, an element its listeners. A lazy image is waited for, and one that
    # is missing does not stop the document.
    'nodes': f'''{AUTO}{A5}<link rel="stylesheet" href="missing.css"><body><canvas id="c" width="100" height="100"></canvas><b id="b">b</b>
<div style="height:5000px"></div><img loading="lazy" src="late.svg" width="100" height="100"><img src="missing.png">
<script>const x = document.getElementById('c').getContext('2d'); x.fillStyle = '#c80000'; x.fillRect(0, 0, 100, 100);
document.getElementById('b').addEventListener('ping', e => {{ e.target.textContent = 'LISTENER'; }});
Paged.registerHandlers(class extends Paged.Handler {{ beforeParsed() {{}}
  afterPreview() {{ document.getElementById('b').dispatchEvent(new Event('ping')); }} }});</script>''',
    # A cover without margins makes the area of the first page wider. The number stays in the area of its own page, and
    # a box with a `bottom` stays on the cover. The margin box has the font of the body.
    'anchor': f'''{AUTO}<style>@page{{size:A5;margin:30mm;@bottom-center{{content:"FOOT"}}}}@page cover{{margin:0;@bottom-center{{content:none}}}}
body{{font:bold 20px/2 monospace}} #cover{{page:cover}} .low{{position:absolute;bottom:0;right:0}}
#toc{{overflow:hidden}} #toc a::after{{content:"RIGHT";position:absolute;right:0}}</style><body>
<section id="cover">Cover<b class="low">LOW</b></section><section id="toc"><p><a href="#toc">Entry</a></p></section>''',
    # The background of the body covers the margins, and `height: 100%` is the height of the page.
    'body': AUTO + '<style>@page{size:A5;margin:20mm}body{background:#c8c800}div{height:100%;display:flex;align-items:end}</style><body><div>END</div>',
    # `vh` is of the cover, so it is not used for the other pages.
    'min-height': AUTO + '<style>@page{size:A5;margin:20mm}@page c{margin:0}.c{page:c}div{min-height:100%;break-after:page}</style><body><div class="c">A</div><div>B</div><div>C</div>',
    # A box wider than the page, which does not make the text smaller.
    'wide': AUTO + '<style>@page{size:A5;margin:20mm}p{font:20pt/1 sans-serif}</style><body><div style="width:200mm;height:9mm;background:red"></div><p>WIDE</p>',
    # One page: nothing makes the body higher than its content.
    'one-page': AUTO + '<style>@page{size:A5;margin:20mm;@footnote{border-top:1px solid}}i{float:footnote}</style><body><h1>Title</h1><p>text<i>note</i></p>',
    # Hooks that are left out give a warning, and the document prints.
    'left-out': f'''<script>window.said = []; console.warn = t => said.push(t);</script>{AUTO}{A5}<script>
Paged.registerHandlers(class extends Paged.Handler {{
  constructor(...a) {{ super(...a); this.chunker.hooks.finalizePage.register(() => {{}}); this.on('x', v => said.push('event' + v)); this.emit('x', 1); }}
  renderNode() {{}} onDeclaration() {{}}
  afterPreview(pages) {{ pages.forEach(() => {{}}); document.body.append('SAID ' + said.join(' ').replace(/[^a-zA-Z0-9 ]/g, '')); }}
}});</script><body>text''',
}
for name, text in DOCS.items():
    open(f'{out}/{name}.html', 'w').write('<!DOCTYPE html><meta charset="utf-8">' + text)
open(f'{out}/extra.css', 'w').write('h1::before{content:"LINKED "}')
open(f'{out}/late.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><rect width="100" height="100" fill="#0000c8"/></svg>')
