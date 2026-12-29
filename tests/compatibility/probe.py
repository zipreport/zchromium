"""probe.py gen DIR JS | check DIR..."""
import re,subprocess,sys,os
L='<p>'+'filler words here '*12+'</p>'
FILL=lambda n:L*n
IMG='data:image/svg+xml,'+"%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='20'%3E%3Crect width='40' height='20' fill='red'/%3E%3C/svg%3E"
run=lambda *a:subprocess.run(a,capture_output=True,text=True).stdout
class P:
    def __init__(s,f):
        s.f=f; s.p=[' '.join(x.split()) for x in run('pdftotext','-layout',f,'-').split('\f')[:-1]]; s.all=' '.join(s.p); s.info=run('pdfinfo',f)
    def on(s,rx,n): return len(s.p)>=n and re.search(rx,s.p[n-1]) is not None
    def words(s,n=1): return [(w[4],*map(float,w[:4])) for w in re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)<',run('pdftotext','-bbox','-f',str(n),'-l',str(n),s.f,'-'))]
    def at(s,w,n=1): return next((x[1:] for x in s.words(n) if x[0]==w),None)
    def px(s,n,color,r=36):
        d=subprocess.run(['pdftoppm','-r',str(r),'-f',str(n),'-l',str(n),s.f],capture_output=True).stdout
        if not d: return []
        _,wh,_,b=d.split(b'\n',3); w,h=map(int,wh.split()); return [(i//3%w,i//3//w) for i in range(0,len(b),3) if all(abs(b[i+k]-color[k])<40 for k in range(3))]
R=(255,0,0)
h='<h2>H{}</h2>'.format
T={
# name: (css, body, check)
'string-two-names':('.a{string-set:x content(),y attr(data-y)}@page{@top-left{content:string(x)}@top-right{content:string(y)}}','<p class=a data-y=YYY>XXX</p>',lambda p:p.on('XXX +YYY.*XXX',1)),
'string-text':('.a{string-set:x content(text)}@page{@top-left{content:string(x)}}','<p>first</p><p class=a>XXX</p>',lambda p:p.on('XXX.*XXX',1)),
'string-literal':('.a{string-set:x "Lit " content()}@page{@top-left{content:string(x)}}','<p>first</p><p class=a>XXX</p>',lambda p:p.on('^Lit XXX',1)),
'string-before':('.a{string-set:x content(before)}.a::before{content:"BEF"}@page{@top-left{content:string(x)}}','<p>first</p><p class=a>XXX</p>',lambda p:p.on('^BEF first',1)),
'string-letter':('.a{string-set:x content(first-letter)}@page{@top-left{content:string(x)}}','<p>first</p><p class=a>QXX</p>',lambda p:p.on('^Q first',1)),
'string-counter':('body{counter-reset:c}.a{counter-increment:c;string-set:x counter(c)}@page{@top-left{content:string(x)}}','<p>first</p><p class=a>XXX</p>',lambda p:p.on('^1 first',1)),
'string-prefix':('.a{string-set:x content()}@page{@top-left{content:"Pre " string(x) " post"}}','<p>first</p><p class=a>XXX</p>',lambda p:p.on('^Pre XXX post first',1)),
'string-first-except':('.a{string-set:x content()}.b{break-before:page}@page{@top-left{content:string(x,first-except)}}','<p>first</p><p class=a>XXX</p><p class=b>second</p>',lambda p:p.on('^first',1) and p.on('^XXX second',2)),
'string-start':('.a{string-set:x content()}.b{break-before:page}@page{@top-left{content:string(x,start)}}','<p>zero</p><p class=a>XXX</p><p class=b>two</p><p class=a>YYY</p>',lambda p:p.on('^XXX two',2)),
'string-start-top':('.a{string-set:x content();break-before:page}@page{@top-left{content:string(x,start)}}','<p>zero</p><p class=a>XXX</p><p class=a>YYY</p>',lambda p:p.on('^YYY YYY',3)),
'element-last':('.a{position:running(r)}@page{@top-left{content:element(r,last)}}','<p>zero</p><div class=a>AAA</div><p>t</p><div class=a>BBB</div><p>u</p>',lambda p:p.on('^BBB zero',1)),
'element-text':('.a{position:running(r)}@page{@top-left{content:"PRE " element(r)}}','<div class=a>AAA</div><p>u</p>',lambda p:p.on('PRE AAA u',1)),
'margin-counter':('body{counter-reset:c}h2{counter-increment:c;break-before:page}@page{@top-left{content:"C" counter(c)}}','<p>z</p>'+h(1)+h(2),lambda p:p.on('^C2 H2',3)),
'margin-opacity':('@page{@top-left{content:"OP";color:#f00;font-size:30pt;opacity:.1}}','<p>z</p>',lambda p:p.on('OP',1) and not p.px(1,R,100)),
'margin-alt':('@page{@top-left{content:"VIS" / "HID"}}','<p>z</p>',lambda p:p.on('^VIS',1) and 'HID' not in p.all),
'margin-var-fallback':('@page{@top-left{content:var(--none,"FALL")}}','<p>z</p>',lambda p:p.on('^FALL',1)),
'margin-maxwidth':('@page{@top-left{content:"aaaa bbbb cccc dddd ffff gggg hhhh iiii jjjj eeee";max-width:20mm}}','<p>z</p>',lambda p:p.at('eeee') and p.at('eeee')[1]>p.at('aaaa')[1]+5),
'nth-of':('.a{page:n;break-before:page}@page:nth(2 of n){@top-left{content:"SECOND"}}','<p>z</p><p class=a>A</p><p class=a>B</p>',lambda p:p.on('SECOND',3) and not p.on('SECOND',2)),
'group-first':('.a{page:n;break-before:page}@page n:first{@top-left{content:"OPEN"}}','<p>z</p><p class=a>A</p>'+FILL(40),lambda p:p.on('OPEN',2) and not p.on('OPEN',3)),
'first-right':('@page:first:right{@top-left{content:"FR"}}',h(1)+'<p style="break-before:page">x</p>',lambda p:p.on('^FR',1) and not p.on('FR',2)),
'counter-inc-doc':('.a{break-before:page;counter-increment:page 5}@page{@top-left{content:"P" counter(page)}}','<p>z</p><p class=a>A</p>',lambda p:p.on('^P7 A',2)),
'counter-reset-page':('.a{break-before:page;counter-reset:page 1}@page{@top-left{content:"P" counter(page)}}','<p>z</p><p>y</p><p class=a>A</p>',lambda p:p.on('^P1 A',2)),
'counter-inc-page':('@page{counter-increment:page 2;@top-left{content:"P" counter(page)}}','<p>z</p><p class=a style="break-before:page">A</p>',lambda p:p.on('^P2 z',1) and p.on('^P4 A',2)),
'target-counters':('ol{counter-reset:i}li{counter-increment:i}a::after{content:"=" target-counters(attr(href),i,".")}','<a href="#t">REF</a><ol><li>a<li>b<ol><li id=t>c</ol></ol>',lambda p:p.on(r'REF=2\.1',1)),
'target-text-after':('a::after{content:"=" target-text(attr(href),after)}h2::after{content:"AFT"}i::after{content:"BAD"}','<a href="#t">REF</a><h2 id=t>HH</h2><i>x</i>',lambda p:p.on('REF= ?AFT',1)),
'target-text':('a::after{content:"=" target-text(attr(href))}','<a href="#t">REF</a><h2 id=t>HH</h2>',lambda p:p.on('REF= ?HH',1)),
'leader':('a::after{content:leader(".") target-counter(attr(href),page)}','<p><a href="#t">REF</a></p><h2 id=t>HH</h2>',lambda p:p.on(r'REF ?\.{20,} ?1',1)),
'bookmark':('h2{bookmark-level:1;bookmark-label:"BOOK"}',h(1),lambda p:b'BOOK' in open(p.f,'rb').read() or b'/Outlines' in open(p.f,'rb').read()),
'notes-inline':('.n{float:footnote;footnote-display:inline}','<p>a<span class=n>NONE</span> b<span class=n>NTWO</span></p>',lambda p:p.at('NONE') and p.at('NTWO') and abs(p.at('NONE')[1]-p.at('NTWO')[1])<3 and p.at('NONE')[1]>600),
'notes-compact':('.n{float:footnote;footnote-display:compact}','<p>a<span class=n>NONE</span> b<span class=n>NTWO</span></p>',lambda p:p.at('NONE') and p.at('NTWO') and abs(p.at('NONE')[1]-p.at('NTWO')[1])<3 and p.at('NONE')[1]>600),
'notes-reset':('body{counter-reset:footnote 10}.n{float:footnote}','<p>a<span class=n>NONE</span></p>',lambda p:p.on(r'11',1) and p.at('NONE') and p.at('NONE')[1]>600),
'notes-max':('.n{float:footnote}@page{@footnote{max-height:30mm}}','<p>a<span class=n>'+'note '*900+'NEND</span></p>'+FILL(3),lambda p:'NEND' in p.all and not p.on('NEND',1) and 'filler' in p.p[0]),
'notes-thead':('.n{float:footnote}','<table><thead><tr><th>HD<span class=n>HNOTE</span></thead>'+'<tr><td>row<br>row'*90+'</table>',lambda p:len(p.p)>2 and all(p.at('HNOTE',i) and p.at('HNOTE',i)[1]>600 for i in (1,2))),
'notes-rtl':('.n{float:footnote}','<div dir=rtl><p>a<span class=n>\u05d0\u05d1\u05d2 NONE</span></p></div>',lambda p:p.at('NONE') and p.at('NONE')[1]>600 and p.at('NONE')[0]>300),
'notes-policy-block':('.n{float:footnote;footnote-policy:block}','<div style="height:215mm">z</div><p>PARA<span class=n>'+'note '*150+'NEND</span></p>',lambda p:p.on('PARA',2) and p.on('NEND',2)),
'thead':('','<table><thead><tr><th>HD</thead>'+'<tr><td>row<br>row'*90+'</table>',lambda p:len(p.p)>2 and all('HD' in x for x in p.p)),
'tfoot':('','<table><tfoot><tr><th>FT</tfoot>'+'<tr><td>row<br>row'*90+'</table>',lambda p:len(p.p)>2 and all('FT' in x for x in p.p)),
'caption':('','<div style="height:237mm">z</div><table><caption>CAP</caption><tr><td style="height:20mm">ROW</table>',lambda p:any('CAP' in x and 'ROW' in x for x in p.p)),
'tall-img':('img{width:20mm;height:400mm;display:block}',f'<img src="{IMG}"><p>end</p>',lambda p:len(p.p)>1 and len(p.px(2,R))>50),
'float-next':('.f{float:left;height:60mm;break-inside:avoid}','<div style="height:220mm">z</div><div class=f>FLO</div><p>txt</p>',lambda p:p.on('FLO',2)),
'fixed':('.f{position:fixed;bottom:0}.b{break-before:page}','<div class=f>FIX</div><p>a</p><p class=b>b</p>',lambda p:p.on('FIX',1) and p.on('FIX',2)),
'always':('.b{break-after:always}','<p class=b>a</p><p>B</p>',lambda p:p.on('B',2)),
'avoid-page':('.b{break-inside:avoid-page;height:60mm}','<div style="height:220mm">z</div><div class=b>TOP<div style="height:50mm"></div>BOT</div>',lambda p:p.on('TOP.*BOT',2)),
'landscape':('@page l{size:A4 landscape}.b{page:l}','<p>a</p><p class=b>b</p>',lambda p:'841' in run('pdfinfo','-f','2','-l','2',p.f).split('size')[1].split('x')[0]),
'orientation':('@page l{page-orientation:rotate-left}.b{page:l}','<p>a</p><p class=b>b</p>',lambda p:re.search(r'2 rot: *(90|270)',run('pdfinfo','-f','2','-l','2',p.f)) is not None),
'margin-var':(':root{--m:50mm}@page{margin:var(--m)}','<p>aa</p>',lambda p:p.at('aa') and abs(p.at('aa')[0]-141.7)<4),
'root-bg':('html{background:#f00}','<p>aa</p>',lambda p:p.px(1,R) and min(p.px(1,R))[0]==0),
'page-image':(f'@page n{{background:url("{IMG}") no-repeat}}.b{{page:n}}','<p>a</p><p class=b>b</p>',lambda p:len(p.px(2,R))>30 and not p.px(1,R)),
'wide':('p{font-size:20pt;line-height:20pt}','<p>aa</p><div style="width:400mm;height:5mm;background:#eee"></div>',lambda p:p.at('aa') and p.at('aa')[3]-p.at('aa')[1]>19),
'links':('','<a href="https://example.com/x">LNK</a>',lambda p:b'example.com/x' in open(p.f,'rb').read()),
'tagged':('',h(1),lambda p:re.search('Tagged: *yes',p.info) is not None),
'alt':('','<img src="missing.png" alt="ALTTEXT">',lambda p:'ALTTEXT' in p.all),
'ligature':('p{font:12pt "Liberation Serif",serif}','<p>office affinity</p>',lambda p:'office affinity' in p.all),
'filter':('p{filter:blur(0.2px)}','<p>FILT</p>',lambda p:'FILT' in p.all),
'page-float':('.f{float:bottom}','<p>a</p><div class=f>FLB</div>'+FILL(2),lambda p:p.at('FLB') and p.at('FLB')[1]>600),
'column-span-float':('div{columns:2}h2{column-span:all}','<div>'+FILL(2)+'<h2>SPAN all</h2>'+FILL(2)+'</div>',lambda p:p.at('SPAN') is not None),
'column-break':('div{columns:2}.b{break-before:column}','<div><p>aa</p><p class=b>bb</p></div>',lambda p:p.at('bb') and p.at('bb')[0]>p.at('aa')[0]+100),
'cmyk':('p{color:device-cmyk(0 1 1 0);font-size:60pt}','<p>MMM</p>',lambda p:len(p.px(1,R,80))>30 or b'DeviceCMYK' in open(p.f,'rb').read()),
'hyphens':('p{hyphens:auto;width:22mm;font-size:12pt}','<p lang=en>extraordinary representation</p>',lambda p:re.search('[a-z][-\u2010\u00ad] ?[a-z]',p.all) is not None),
'widows':('p{widows:4;orphans:4;line-height:10mm;margin:0;width:20mm}','<div style="height:222mm">z</div><p>l1<br>l2<br>l3<br>l4<br>l5<br>l6</p>',lambda p:p.on('l1',2)),
'env-inset':('@page{margin:0;page-margin-safety:add}','<p>aa</p>',lambda p:None),
'margin-break':('.b{margin-top:30mm;margin-break:discard}.c{break-before:page}','<p>a</p><p class="b c">BB</p>',lambda p:p.at('BB',2) and p.at('BB',2)[1]<90),
'continue':('.b{line-clamp:2 "MORE"}','<div class=b>'+FILL(2)+'</div>',lambda p:'MORE' in p.all),
}
BASE='@page{size:A4;margin:20mm}body{margin:0;font:11pt sans-serif}p{margin:0 0 2mm}'
if sys.argv[1]=='gen':
    d,js=sys.argv[2:]
    for x in ('plain','paged'): os.makedirs(f'{d}/{x}')
    open(f'{d}/paged/paged.js','w').write(open(js).read())
    for n,(c,b,_) in T.items():
        # paged.js reads style sheets only
        rules=''
        for i,m in enumerate(re.findall(r'style="(break[^"]*)"',b)): b=b.replace(f'style="{m}"',f'id=s{i}'); rules+=f'#s{i}{{{m}}}'
        doc=f'<!DOCTYPE html><html lang=en><head><meta charset=utf-8><title>{n}</title><style>{BASE}{c}{rules}</style>@@</head><body>{b}</body></html>'
        open(f'{d}/plain/{n}.html','w').write(doc.replace('@@','')); open(f'{d}/paged/{n}.html','w').write(doc.replace('@@','<script src="paged.js"></script>'))
else:
    print(f'{"":22}',*(os.path.basename(d)[:9].ljust(9) for d in sys.argv[2:]))
    for n,(_,_,c) in T.items():
        r=[]
        for d in sys.argv[2:]:
            try: v=c(P(f'{d}/{n}.html.pdf')); r.append('yes' if v else 'no')
            except Exception as e: r.append('ERR '+type(e).__name__[:5])
        print(n.ljust(22),*(x.ljust(9) for x in r))
