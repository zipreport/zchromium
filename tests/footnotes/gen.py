import os,sys
D=sys.argv[1]
FN='.f{float:footnote;font-size:10px;line-height:12px}.f::footnote-call{content:counter(fn);font-size:8px;vertical-align:super;}.f{counter-increment:fn}.f::footnote-marker{content:counter(fn) ". "}'
def doc(name,css,body): open(f'{D}/{name}.html','w').write(f'<!DOCTYPE html><meta charset=utf-8><style>@page{{size:A5;margin:20mm}}body{{font:12px/1.3 sans-serif;margin:0;counter-reset:fn}}{FN}{css}</style><body>{body}')
n=[0]
def note(w=6):
    n[0]+=1; return f'CALL{n[0]}x<span class=f>NOTE{n[0]}x {"word "*w}</span>'
L=lambda k:' '.join(f'w{k}t{i}' for i in range(40))
def reset(): n[0]=0
for px in (9,12,13,14,15,16,17,20,24):
    reset(); doc(f'size{px}',f'body{{font-size:{px}px}}',''.join(f'<p>{L(k)} {note()} end{k}</p>' for k in range(14)))
reset(); doc('chapters','section{break-before:page}',''.join(f'<section><h1>CH{i}</h1><p>{note(40)}</p><p>{L(i)}</p></section>' for i in range(1,6)))
reset(); doc('avoid','.k{break-inside:avoid;border:1px solid;height:40mm}',f'<p>{note(40)}</p>'+''.join(f'<div class=k>BOX{i} {note() if i%3==0 else ""}<br>'+'<br>'.join(f'b{i}l{j}' for j in range(6))+f' LAST{i}</div>' for i in range(1,13)))
reset(); doc('list','',f'<ul>'+''.join(f'<li>{L(k)} {note()}' for k in range(25))+'</ul>')
reset(); doc('table','td,th{border:1px solid;vertical-align:top}table{border-collapse:collapse}','<table><thead><tr><th>HEADA<th>HEADB</thead>'+''.join(f'<tr><td>{L(k)} {note()}<td>c{k} {note()}' for k in range(18))+'</table>')
reset(); doc('grid','.g{display:grid;grid-template-columns:1fr 1fr}',''.join(f'<div class=g><div>{L(k)} {note()}</div><div>c{k} {note()}</div></div>' for k in range(18)))
reset(); doc('columns','.c{columns:2}','<div class=c>'+''.join(f'<p>{L(k)} {note()}</p>' for k in range(25))+'</div>')
reset(); doc('relative','.r{position:relative}',''.join(f'<div class=r><p>{L(k)} {note()}</p></div>' for k in range(14)))
reset(); doc('dense','',''.join(f'<p>a{k} {note(20)}</p>' for k in range(40)))
reset(); doc('long','','<p>'+L(0)+note(1500)+'</p>'+''.join(f'<p>{L(k)}</p>' for k in range(1,12)))
reset(); doc('strings','h1{string-set:title content();break-before:page}@page{@top-left{content:"T:" string(title) "|"}@bottom-right{content:counter(page) "/" counter(pages)}}','<p>intro</p>'+''.join(f'<h1>Chapter{i}</h1>'+''.join(f'<p>{L(k)}</p>' for k in range(16 if i%2 else 3)) for i in range(1,7)))
reset(); doc('big','h1{string-set:title content();break-before:page}@page{@top-left{content:string(title)}}',''.join(f'<h1>Chapter{i}</h1>'+''.join(f'<p>{L(k)} {L(k)} {note() if k%9==0 else ""}</p>' for k in range(63)) for i in range(26)))
reset(); doc('bignone','h1{break-before:page}',''.join(f'<h1>Chapter{i}</h1>'+''.join(f'<p>{L(k)} {L(k)}</p>' for k in range(63)) for i in range(26)))
# notes with numbered words, so that a lost or repeated word shows
def words(k,c): return f'CALL{k}x<span class=f>NOTE{k}x '+' '.join(f'n{k}w{i}' for i in range(c))+f'</span>'
P=lambda a,b:''.join(f'<p>{L(k)}</p>' for k in range(a,b))
doc('split-start','','<p>'+L(0)+words(1,1500)+'</p>'+P(1,14))
doc('split-middle','',P(0,5)+'<p>'+L(5)+words(1,900)+'</p>'+P(6,16))
doc('split-end','',P(0,5)+'<p>LAST1 '+words(1,1500)+'</p>')
doc('split-two','',P(0,3)+'<p>'+L(3)+words(1,700)+'</p>'+P(4,6)+'<p>'+L(6)+words(2,700)+'</p>'+P(7,16)+'<p>'+L(16)+words(3,5)+'</p>'+P(17,20))
doc('split-short','',''.join(f'<p>{L(k)} {words(k+1,30)}</p>' for k in range(30)))
doc('split-blocks','.f p{margin:4px 0}',P(0,4)+'<div>'+L(4)+'CALL1x<div class=f>NOTE1x'+''.join('<p>'+' '.join(f'n1w{j*50+i}' for i in range(50))+'</p>' for j in range(20))+'</div></div>'+P(5,14))
doc('split-sizes','@page:left{size:A4 landscape}','<p>'+L(0)+words(1,1500)+'</p>'+P(1,14))
doc('fixed','.x{position:fixed;top:0;right:0}','<div class=x>FIXEDx</div>'+''.join(f'<p>{L(k)} {words(k+1,12)}</p>' for k in range(20)))
doc('absolute','.a{position:absolute;top:30mm;left:0;width:60mm}.r{position:relative;height:60mm}',P(0,2)+'<div class=r><div class=a>'+L(2)+words(1,12)+'</div></div>'+P(3,12))
doc('transform','.t{transform:translateX(3mm);padding-right:5mm}',''.join(f'<div class=t><p>{L(k)} {words(k+1,12)}</p></div>' for k in range(16)))
doc('float','.l{float:left;width:45mm}',''.join(f'<div class=l>{L(k)} {words(k+1,12)}</div><p>{L(k+50)}</p>' for k in range(10)))
# the area, the policies and the display of the notes
AR='@page{@footnote{%s}}'
doc('area-box',AR%'border-top:2mm solid red;padding:5mm;margin-top:8mm;background:#eee',''.join(f'<p>{L(k)} {words(k+1,30)}</p>' for k in range(20)))
doc('area-max',AR%'max-height:25mm','<p>'+L(0)+words(1,900)+'</p>'+P(1,30))
doc('area-max-tiny',AR%'max-height:3mm','<p>'+L(0)+words(1,40)+'</p>'+P(1,30))
doc('area-min',AR%'min-height:40mm;border-top:1px solid',''.join(f'<p>{L(k)} {words(k+1,8)}</p>' for k in range(16)))
for v in 'inline','compact': doc('display-'+v,'.f{footnote-display:'+v+'}',''.join(f'<p>{L(k)} {words(k+1,3 if k%3 else 40)}</p>' for k in range(24)))
for v in 'line','block': doc('policy-'+v,'.f{footnote-policy:'+v+'}',''.join(f'<p>{L(k)} {words(k+1,90)} {L(k+50)}</p>' for k in range(14)))
doc('policy-block-long','.f{footnote-policy:block}','<p>'+L(0)+words(1,1500)+'</p>'+P(1,14))
doc('margins','.f{margin:3mm 0 3mm 10mm}','<p>'+L(0)+words(1,900)+'</p>'+P(1,8)+''.join(f'<p>{L(k)} {words(k-8,12)}</p>' for k in range(10,20)))
doc('page-numbers','@page{counter-reset:footnote}.f{counter-increment:none}.f::footnote-call{content:counter(footnote)}.f::footnote-marker{content:counter(footnote) ". "}',''.join(f'<p>{L(k)} {words(k+1,20)}</p>' for k in range(30)))
for t in 'header','footer': doc(t+'-note','td,th{border:1px solid;vertical-align:top}',f'<table><{dict(header="thead",footer="tfoot")[t]}><tr><th>HEADA CALL1x<span class=f>NOTE1x in the {t}</span></{dict(header="thead",footer="tfoot")[t]}>'+''.join(f'<tr><td>{L(k)} {words(k+2,6)}' for k in range(24))+'</table>')
