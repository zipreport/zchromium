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
