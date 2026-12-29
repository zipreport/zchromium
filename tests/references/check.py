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
    if len(toc) != 14 and name not in ('text', 'roman', 'ranges', 'increment') and not name.startswith(('string', 'leader')):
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
    if name == 'string-counter':
        chapter = first = 0
        for i, p in enumerate(pages):
            if m := re.search(r'HEAD(\d+)', p):
                chapter, first = int(m.group(1)) + 1, i + 1
            roman = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV'][chapter]
            if f'STR{chapter}/{roman}/{first}\n' not in p:
                errors.append(f'header of page {i + 1}')
    if name == 'string-start':
        last = ''
        for i, p in enumerate(pages):
            here = re.findall(r'^\s*(S\d)$', p, re.M)
            first = re.search(r'START\[.*?\]\s*(S\d)\n', p)
            want = first.group(1) if first else last
            if f'START[{want}]' not in p:
                errors.append(f'header of page {i + 1} is not {want}')
            last = here[-1] if here else last
    if name == 'increment':
        want = 0
        for i, p in enumerate(pages):
            want = 42 if 'RES' in p else want + (6 if 'INC' in p else 1)
            if number[i] != str(want):
                errors.append(f'page {i + 1} is {number[i]}, not {want}')
            if 'INC' in p and f'REF{want}\n' not in pages[0]:
                errors.append('reference')
    if name.startswith('leader'):
        xml = subprocess.run(['pdftotext', '-bbox-layout', '-l', '1', pdf, '-'], capture_output=True, text=True).stdout
        side, right_to_left = 15 * 72 / 25.4, name == 'leader-right'
        lines = {}
        for x0, y0, x1, y1, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)<', xml):
            lines.setdefault(round(float(y1)), []).append((float(x0), float(x1), t))
        lines = [sorted(l) for l in lines.values() if any('TOC' in t for _, _, t in l)]
        if len(lines) != 14:
            errors.append(f'{len(lines)} lines with an entry')
        for line in lines:
            words = ' '.join(t for _, _, t in line); n = int(re.search(r'TOC(\d+)', words).group(1))
            end = line[0][0] - side - 20 * 72 / 25.4 if right_to_left else 148 / 25.4 * 72 - side - line[-1][1]
            if name == 'leader-float' and n < 5:
                end -= 30 * 72 / 25.4
            if abs(end) > 1:
                errors.append(f'entry {n} ends {end:.1f} pt from the side')
            real = [number[i] for i, p in enumerate(pages) if re.search(rf'HEAD{n}\b', p)]
            if real != re.findall(r'^\d+' if right_to_left else r'\d+$', words):
                errors.append(f'entry {n}: {words[-6:]}, is on {real}')
            mark = '.' if name != 'leader-names' else ' ' if (n + 1) % 3 == 0 else '_' if n % 2 else '.'
            if mark != ' ' and words.count(mark) < 3:
                errors.append(f'entry {n} has {words.count(mark)} marks')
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
