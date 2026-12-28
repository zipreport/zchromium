# short notes at every position near the end of a page; run gen.py's check.py on the result
import sys
D=sys.argv[1]
CSS='@page{size:A5;margin:20mm}body{font:12px/1.3 sans-serif;margin:0}p{margin:0}.f{float:footnote;font-size:10px;line-height:12px}.f::footnote-marker{content:"m "}'
for n in range(28,43):
    fill=''.join(f'<p>a{i}</p>' for i in range(n))
    note=lambda k,c=30: f'CALL{k}x<span class=f>NOTE{k}x '+' '.join(f'n{k}w{i}' for i in range(c))+'</span>'
    for name,body in {
        'last':f'<p>LAST1 {note(1)}</p>',
        'more':f'<p>LAST1 {note(1)}</p>'+''.join(f'<p>b1l{i}</p>' for i in range(20)),
        'para':'<p>'+' '.join(f'w1t{i}' for i in range(60))+f' {note(1)} '+' '.join(f'w2t{i}' for i in range(60))+'</p>',
        'pair':f'<p>LAST1 {note(1)}</p><p>LAST2 {note(2,60)}</p><p>LAST3 {note(3,8)}</p>'}.items():
        open(f'{D}/{name}{n}.html','w').write(f'<!DOCTYPE html><meta charset=utf-8><style>{CSS}</style>{fill}{body}')
