"""Compare the page numbers in the PDFs of gen.py with the numbers printed on the pages: check.py DIR"""
import glob, os, re, subprocess, sys
bad = 0
for pdf in sorted(glob.glob(sys.argv[1] + '/*.pdf')):
    name = os.path.basename(pdf)[:-4]
    pages = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')[:-1]
    number = [m.group(1) if (m := re.search(r'PAGE([0-9ivxlc]+)', p)) else None for p in pages]
    errors = []
    whole = '\n'.join(pages)
    toc = re.findall(r'TOC(\d+) = (\d+)\.', whole)
    if len(toc) != 14 and name not in ('text', 'roman', 'ranges'):
        errors.append(f'{len(toc)} contents entries')
    for n, page in toc:
        real = [number[i] for i, p in enumerate(pages) if re.search(rf'HEAD{n}\b', p)]
        if real and real != [page]:
            errors.append(f'chapter {n}: {page}, is on {real}')
    if name.startswith('index'):
        words = re.findall(r'IDX-(\w+): ([\d,\s]+)\.', whole)
        if len(words) != 5:
            errors.append(f'{len(words)} index words')
        for word, listed in words:
            real = [number[i] for i, p in enumerate(pages) if f'KEY-{word}' in p]
            if re.findall(r'\d+', listed) != real:
                errors.append(f'{word}: {listed}, is on {real}')
    if name == 'reset' and (number[1:].count('1') != 1 or '2' not in number[2:]):
        errors.append('no reset')
    if name == 'running':
        errors += [f'header of page {i + 1}' for i, p in enumerate(pages) if f'RUN{i + 1}/{len(pages)}' not in p]
    if name == 'text':
        errors += [f'text on page {i + 1}' for i, p in enumerate(pages) if set(re.findall(r'HERE(\d+)', p)) - {number[i]}]
    if name == 'roman' and number[0] != 'i':
        errors.append(f'first page is {number[0]}')
    if name == 'ranges':
        ranges = re.findall(r'RANGE(\d+): (\d+)-(\d+)\.', whole)
        starts = [i for i, p in enumerate(pages) if re.search(r'HEAD\d', p)]
        ends = [i - 1 for i in starts[1:]] + [next(i for i, p in enumerate(pages) if 'ROW 1\n' in p) - 1]
        if [(a, b) for _, a, b in ranges] != [(number[a], number[b]) for a, b in zip(starts, ends)]:
            errors.append(f'ranges {ranges}')
        for i, p in enumerate(pages):
            rows = [int(n) for n in re.findall(r'ROW (\d+)', p)]
            if rows and f'SUM{sum(rows)}\n' not in p:
                errors.append(f'total of page {i + 1}')
    bad += bool(errors) or not pages
    print(f'{name:12} pages {len(pages):3} entries {len(toc):2} wrong {len(errors)} {errors[:3]}')
sys.exit(bool(bad))
