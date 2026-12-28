"""Check the PDFs of gen.py: the header is on each page, once, inside the margin box: check.py DIR"""
import glob, os, re, subprocess, sys
bad = 0
for pdf in sorted(glob.glob(sys.argv[1] + '/*.pdf')):
    name = os.path.basename(pdf)[:-4]
    xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
    pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
    want = {'unused': 0, 'twice': 2}.get(name, 1); wrong = []
    for n, (w, h, words) in enumerate(pages, 1):
        w, h = float(w), float(h); at = {}
        for x0, y0, x1, y1, t in re.findall(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(HEAD[LR]|BEF.AFT.X)<', words):
            t = 'HEADR' if t == 'BEF|AFT|X' else t
            if name == 'inline' and float(y1) > 22 * 72 / 25.4:
                continue  # the element itself
            at.setdefault(t, []).append((float(x0), float(y0), float(x1), float(y1)))
        left, right = at.get('HEADL', []), at.get('HEADR', [])
        ok = len(left) == want and len(right) == want
        margin = 22 * 72 / 25.4
        ok = ok and all(y1 < margin or y0 > h - margin for _, y0, _, y1 in left + right)
        if ok and name in ('flex', 'widths', 'widths-pages', 'notes', 'fixed', 'layers'):
            side = 15 * 72 / 25.4  # from edge to edge of the page area
            ok = abs(left[0][0] - side) < 3 and abs(right[0][2] - (w - side)) < 3
        if not ok:
            wrong.append(n)
    body = subprocess.run(['pdftotext', pdf, '-'], capture_output=True, text=True).stdout
    lost = len(set(re.findall(r'text (\d+) of', open(pdf[:-4] + '.html').read())) - set(re.findall(r'text\s+(\d+)\s+of', body)))
    if wrong or lost or not pages:
        bad += 1
    print(f'{name:13} pages {len(pages):3} wrong {len(wrong):3} {wrong[:8]} lost text {lost}')
sys.exit(bool(bad))
