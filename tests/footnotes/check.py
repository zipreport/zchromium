import subprocess,sys,re,glob,os,collections
failed=0
for f in sorted(glob.glob(sys.argv[1]+'/*.pdf')):
    x=subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True,text=True).stdout
    pages=[[(float(a),float(b),t) for a,b,t in re.findall(r'yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">([^<]*)<',p)] for p in x.split('<page ')[1:]]
    src=open(f[:-4]+'.html').read(); total=len(set(re.findall(r'NOTE\d+x',src)))
    C=collections.defaultdict(list);N=collections.defaultdict(list);bad=[];mingap=99
    for i,p in enumerate(pages):
        for a,b,t in p:
            if m:=re.search(r'CALL(\d+)x',t): C[m[1]].append(i)
            if m:=re.search(r'NOTE(\d+)x',t): N[m[1]].append(i)
        nt=[a for a,b,t in p if re.search(r'NOTE\d+x|^n\d+w\d+$',t)]
        if nt:
            top=min(nt); body=[b for a,b,t in p if re.match(r'(w\d+t\d+|b\d+l\d+|c\d+|a\d+|CALL|end\d+|LAST)',t)]
            if body: mingap=min(mingap,top-max(body))
    wrong=[k for k in C if N[k]!=sorted(set(C[k]))]
    dup=[t for t,c in collections.Counter(t for p in pages for _,_,t in p if re.match(r'(end\d+|b\d+l\d+|LAST\d+|CH\d+$)',t)).items() if c!=1]
    # the words of the notes: all of them, once, and in order
    seq=collections.defaultdict(list)
    for p in pages:
        for a,b,t in p:
            if m:=re.match(r'n(\d+)w(\d+)$',t): seq[m[1]].append(int(m[2]))
    want=collections.Counter(re.findall(r'\bn(\d+)w\d+\b',src)); torn=[k for k in want if seq[k]!=list(range(want[k]))]
    miss=set(re.findall(r'(?:end\d+|w\d+t\d+|LAST\d+)\b',re.sub('<[^>]*>',' ',src)))-{t for p in pages for _,_,t in p}
    top=[round(a) for p in pages for a,b,t in p if re.match(r'CH\d+$',t)]
    empty=sum(not p for p in pages)
    print(f'{os.path.basename(f)[:-4]:10} pages {len(pages):3} notes {sum(map(len,N.values()))}/{total} wrong-page {len(wrong)} torn {len(torn)} missing-text {len(miss)} twice {len(dup)} empty-pages {empty} gap {mingap:.1f}'+(f' chapter-tops {top}' if top else ''))
    failed|=bool(torn or miss or dup or empty)
sys.exit(failed)
