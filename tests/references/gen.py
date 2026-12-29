"""Write the HTML documents for the page number tests: gen.py DIR"""
import os, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
BASE = 'html{font:11pt/14pt sans-serif}body{margin:0}p{margin:0 0 6pt}@page{size:A5;margin:20mm 15mm;@bottom-center{content:"PAGE" counter(page)}}'
WORDS = ['amber', 'birch', 'cedar', 'delta', 'ember']

def text(first, count):
    # A word of the index in every 23rd paragraph, sometimes twice.
    lines = []
    for i in range(first, first + count):
        word = f' <b class="k" data-word="{WORDS[i // 23 % 5]}">KEY-{WORDS[i // 23 % 5]}</b>' if i % 23 == 0 else ''
        lines.append(f'<p>text {i} of the body, which goes on for a while so that the pages fill up.{word * (1 + i % 2)}</p>')
    return ''.join(lines)

CHAPTERS = ''.join(f'<h2 id="c{n}">Chapter {n} HEAD{n}</h2>{text(n * 130, 130)}' for n in range(14))
SHORT = CHAPTERS[:CHAPTERS.index('<h2 id="c6"')]
TOC = '<div class="toc">' + ''.join(f'<p><a href="#c{n}">TOC{n}</a></p>' for n in range(14)) + '</div>'
TOC_CSS = '.toc a::after{content:" = " target-counter(attr(href),page) "."}h2{break-before:page}a{color:#000}'
INDEX = '''<div id="index"></div><script>
addEventListener('pagelayout', e => {
  window.calls = (window.calls || 0) + 1;
  const words = {};
  for (const k of document.querySelectorAll('.k')) (words[k.dataset.word] ??= new Set()).add(e.detail.numbers.get(k));
  document.querySelector('#index').innerHTML = Object.keys(words).sort().map(w => `<p>IDX-${w}: ${[...words[w]].join(', ')}.</p>`).join('');
});</script>'''
LEADER = '.toc p{margin:0}.toc a::after{content:leader(%s) target-counter(attr(href),page)}h2{break-before:page}a{color:#000}'
TITLES = '<div class="toc">' + ''.join(f'<p><a href="#c{n}">TOC{n}{" long" * (n * 3 % 11)}</a></p>' for n in range(14)) + '</div>'
DOCS = {
    # name: (style, body)
    # string-set with counters: of the document, in another style, and of the page.
    'string-counter': ('body{counter-reset:c}h2{counter-increment:c;break-before:page;string-set:s "STR" counter(c) "/" counter(c,upper-roman) "/" counter(page)}@page{@top-center{content:string(s)}}', CHAPTERS),
    # The first thing on a page, in the middle of a page, and first after a break.
    'string-start': ('h2{string-set:s content()}.p{break-before:page}@page{@top-center{content:"START[" string(s,start) "]"}}',
                     f'<h2>S0</h2>{text(0, 40)}<h2>S1</h2>{text(40, 40)}<div class="p"><section><h2>S2</h2></section>{text(80, 40)}</div>'),
    'increment': ('.p{break-before:page}.i{counter-increment:page 5}.r{counter-reset:page 40;counter-increment:page 2}a::after{content:target-counter(attr(href),page)}',
                  f'<p><a href="#i">REF</a></p>{text(0, 40)}<div class="p i" id="i">INC</div>{text(40, 40)}<div class="p r">RES</div>{text(80, 40)}'),
    'leader': (LEADER % '"."', TITLES + CHAPTERS),
    'leader-names': (LEADER % 'dotted' + '.toc p:nth-child(2n) a::after{content:leader(solid) target-counter(attr(href),page)}.toc p:nth-child(3n) a::after{content:leader(space) target-counter(attr(href),page)}', TITLES + CHAPTERS),
    'leader-right': (LEADER % '" . "' + '.toc{direction:rtl;padding-left:20mm;font-size:9pt}', TITLES.replace('>TOC', '>\u05d0\u05d1\u05d2 TOC').replace(' long', ' \u05d3\u05d4').replace('</a>', ' \u05d5\u05d6</a>') + CHAPTERS),
    # Lines beside a float: it is 30 mm wide, and the first five entries are next to it.
    'leader-float': (LEADER % '"."' + '.f{float:right;width:30mm;height:70pt}p{font:11pt/14pt sans-serif}',
                     TITLES.replace('<p>', '<div class="f"></div><p>', 1).replace(' long', ' x') + CHAPTERS),
    'toc-long': (TOC_CSS, TOC + CHAPTERS),
    'index-end': (TOC_CSS, TOC + CHAPTERS + '<h2>Index</h2>' + INDEX),
    # The index moves everything after it, more so as it gets longer.
    'index-start': (TOC_CSS + '#index p{margin:0 0 60mm}', TOC + INDEX + CHAPTERS),
    'reset': (TOC_CSS + '.r{counter-reset:page 1}', TOC + CHAPTERS.replace('<h2 id="c1"', '<h2 class="r" id="c1"')),
    'running': (TOC_CSS + '.h{position:running(h)}.h::after{content:"RUN" counter(page) "/" counter(pages)}@page{@top-right{content:element(h)}}',
                '<div class="h">H </div>' + TOC + CHAPTERS),
    'text': (TOC_CSS + 'p::after{content:" HERE" counter(page)}', TOC + SHORT),
    'roman': (TOC_CSS + '.toc{page:front}@page front{@bottom-center{content:"PAGE" counter(page,lower-roman)}}', TOC + SHORT),
    # Pages of a chapter as a range, and the total of the rows so far at the end of each page.
    'ranges': (TOC_CSS + '@page{@top-right{content:string(sum,last)}}.row{string-set:sum attr(data-sum)}',
               '<div id="ranges"></div>' + SHORT + '<h2>Rows</h2>' + ''.join(f'<p class="row">ROW {n}</p>' for n in range(1, 200)) + '''<script>
addEventListener('pagelayout', e => {
  const page = x => e.detail.numbers.get(x), heads = [...document.querySelectorAll('h2')];
  document.querySelector('#ranges').innerHTML = heads.slice(0, -1).map((h, i) => `<p>RANGE${i}: ${page(h)}-${page(heads[i + 1].previousElementSibling)}.</p>`).join('');
  const sums = {};
  for (const row of document.querySelectorAll('.row')) {
    const p = e.detail.pages.get(row);
    row.dataset.sum = 'SUM' + (sums[p] = (sums[p] || 0) + Number(row.textContent.slice(4)));
  }
});</script>'''),
}
for name, (style, body) in DOCS.items():
    with open(f'{out}/{name}.html', 'w') as f:
        f.write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{name}</title><style>{BASE}{style}</style>{body}</html>')
