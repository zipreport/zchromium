# Copies the feature cases with the script of paged.js, and moves paged media properties from style="" to a style sheet.
import os,re,shutil,sys
src,dst,js=sys.argv[1:]
shutil.copytree(src,dst); shutil.copy(js,dst+'/fonts/paged.polyfill.js')
P=re.compile(r'(?<![-\w])(page|break-[a-z]+|page-break-[a-z]+|string-set|position:\s*running|float:\s*footnote|counter-[a-z]+)\s*[:(]|footnote|running')
for d in os.listdir(dst):
    f=f'{dst}/{d}/report.html'
    if not os.path.exists(f): continue
    s=open(f).read(); rules=[]
    def tag(m):
        t=m.group(0); st=re.search(r'\sstyle="([^"]*)"',t)
        if not st or not P.search(st.group(1)): return t
        n=f'zz{len(rules)}'; rules.append(f'.{n}.{n}.{n}{{{st.group(1)}}}'); t=t.replace(st.group(0),'')
        c=re.search(r'\sclass="([^"]*)"',t)
        return t.replace(c.group(0),f' class="{c.group(1)} {n}"') if c else re.sub(r'^<([\w-]+)',rf'<\1 class="{n}"',t)
    s=re.sub(r'<[a-zA-Z][^<>]*>',tag,s)
    add=(f'<style>{"".join(rules)}</style>' if rules else '')+'<script src="fonts/paged.polyfill.js"></script>'
    if '</head>' in s: s=s.replace('</head>',add+'</head>',1)
    elif '</style>' in s: i=s.index('</style>')+8; s=s[:i]+add+s[i:]
    else: s=add+s
    open(f,'w').write(s); print(d,len(rules))
