"""Check the PDFs of gen.py: check.py DIR"""
import glob, os, re, subprocess, sys
run = lambda *a: subprocess.run(a, capture_output=True).stdout
bad = 0
def pixels(pdf, page, dpi=72):
    head, size, _, data = run('pdftoppm', '-r', str(dpi), '-f', str(page), '-l', str(page), pdf).split(b'\n', 3)
    w, h = map(int, size.split())
    mm = lambda v: int(v / 25.4 * dpi)
    return w, h, lambda x, y: tuple(data[3 * (mm(y) * w + mm(x)):][:3])
for pdf in sorted(glob.glob(sys.argv[1] + '/*.pdf')):
    name = os.path.basename(pdf)[:-4]
    pages = run('pdftotext', '-layout', pdf, '-').decode().split('\f')[:-1]
    errors = []
    whole = ''.join(pages)
    starts = {int(n): i + 1 for i, p in enumerate(pages) for n in re.findall(r'SEC(\d+)\.', p)}
    for i, p in enumerate(pages):
        if f'PAGE{i + 1}/{len(pages)}' not in p:
            errors.append(f'number of page {i + 1}')
        side = 'RIGHT' if (i % 2 == 0) != name.startswith('rtl') else 'LEFT'
        if side not in p:
            errors.append(f'side of page {i + 1}')
        body = re.search(r'text|SEC|NOTE|note|ROW|more|TOC|CAPTION', p)
        if name != 'right-kinds' and bool(body) == ('BLANK' in p):
            errors.append(f'blank page {i + 1}')
    sides = {'right': 1, 'left': 0, 'recto-after': 1, 'verso-inner': 0, 'rtl-recto': 1, 'right-notes': 1, 'right-many': 1, 'group-toc': 1, 'right-kinds': 1}
    if name in sides:
        errors += [f'section {n} on page {p}' for n, p in starts.items() if (n or name in ('group-toc', 'right-kinds')) and p % 2 != sides[name]]
        blanks = sum('BLANK' in p for p in pages)
        if any('BLANK' in a and 'BLANK' in b for a, b in zip(pages, pages[1:])) or not blanks and name != 'right-notes':
            errors.append(f'{blanks} blank pages')
    if name == 'right-kinds' and [i + 1 for i, p in enumerate(pages) if 'BLANK' in p] != [2, 4, 6]:
        errors.append('blank pages')
    if name == 'always' and len(set(starts.values())) != 9:
        errors.append('no break')
    if name == 'right-notes' and ('NOTEEND' not in whole or any(len(re.findall(rf'\b{w}\b', whole)) != 400 for w in ('note', 'text'))):
        errors.append('note lost')
    if name in ('right', 'left', 'recto-after', 'verso-inner', 'always') and whole.count('text ') != 143:
        errors.append(f'{whole.count("text ")} lines of 143')
    if name == 'group':
        for i, p in enumerate(pages[1:], 1):
            want = 'OPENING' if 'SEC' in p else 'CHAPTER'
            if want not in p:
                errors.append(f'page {i + 1} is not {want}')
    if name == 'group-toc':
        errors += [f'contents {a}: {b}' for a, b in re.findall(r'TOC(\d+)=(\d+)\.', whole) if starts[int(a)] != int(b)]
    if name.startswith('caption'):
        errors += [f'caption {n}' for n in range(40) if not any(f'CAPTION{n}.' in p and f'ROW{n}.' in p for p in pages)]
    if name == 'bleed':
        for i, p in enumerate(pages):
            w, h, at = pixels(pdf, i + 1)
            band = re.search(r'SEC[1357]\.', p)
            if abs(w - 158 / 25.4 * 72) > 2 or abs(h - 220 / 25.4 * 72) > 2:
                errors.append(f'page {i + 1} is {w}x{h}')
            blue = [xy for xy in ((2, 6), (75, 7), (156, 6), (2, 215), (75, 212), (40, 217)) if at(*xy)[2] > 150 and at(*xy)[0] < 60]
            if (len(blue) >= 2) != bool(band):
                errors.append(f'page {i + 1}: band at {blue}')
        if len(re.findall('text ', whole)) != 4 * 45 + 4 * 3:
            errors.append('text lost or twice')
    if name == 'images':
        def channel(page, *points):
            w, h, at = pixels(pdf, page)
            return {''.join('rgb'[i] for i in range(3) if at(*xy)[i] > 150 and sum(at(*xy)) < 300) for xy in points}
        if channel(4, (1, 1), (157, 1), (1, 218), (157, 218), (79, 110)) != {'r'} or abs(pixels(pdf, 4)[0] - 158 / 25.4 * 72) > 2:
            errors.append('image of a named page')
        if channel(2, (20, 25)) != {'g'} or channel(1, (20, 25)) != {''}:
            errors.append('image of a left page')
        w, h, at = pixels(pdf, 3)
        if not any(at(x, y)[2] > 150 and at(x, y)[0] < 60 for x in range(134, 147) for y in range(1, 20)):
            errors.append('image in a margin box')
    if name == 'bleed-sides' and set(re.findall(rb'MediaBox \[0 0 ([\d.]+ [\d.]+)', open(pdf, 'rb').read())) and pixels(pdf, 1)[0] != round((148 + 3) / 25.4 * 72):
        errors.append(f'width {pixels(pdf, 1)[0]}')
    bad += bool(errors) or not pages
    print(f'{name:14} pages {len(pages):3} blank {sum("BLANK" in p for p in pages):2} wrong {len(errors)} {errors[:3]}')
sys.exit(bool(bad))
