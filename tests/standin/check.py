"""Checks the PDF files of the documents that gen.py writes. Usage: check.py DIR"""
import re
import subprocess
import sys

root = sys.argv[1]


def run(*command):
    return subprocess.run(command, capture_output=True, check=True).stdout


def text(name):
    return re.sub(r'[ \n]+', ' ', run('pdftotext', '-layout', f'{root}/{name}.pdf', '-').decode())


def corner(name):
    """Size of the page and the left and top of the first word, in points."""
    page = run('pdftotext', '-bbox', f'{root}/{name}.pdf', '-').decode()
    return [round(float(v)) for v in re.search(r'<page width="([\d.]+)" height="([\d.]+)"', page).groups()
            + re.search(r'<word xMin="([\d.]+)" yMin="([\d.]+)"', page).groups()]


def colours(name):
    found = set()
    head, data = run('pdftoppm', '-r', '20', f'{root}/{name}.pdf').split(b'\n255\n', 1)
    width = int(head.split()[1])
    for page in re.split(rb'P6\n\d+ \d+\n255\n', data):
        # The page can end inside the last line and the last pixel of a line.
        found |= {page[i:i + 3].hex() for i in range(0, len(page) - 3 * width, 3) if i // 3 % width != width - 1}
    return found


def word(name, text):
    """Page, right, bottom and height of a word, in points."""
    for number, page in enumerate(run('pdftotext', '-bbox', f'{root}/{name}.pdf', '-').decode().split('<page ')[1:], 1):
        if found := re.search(rf'yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">{text}<', page):
            top, right, bottom = map(float, found.groups())
            return [number, right, bottom, bottom - top]


def near(a, b):
    return all(abs(x - y) <= 2 for x, y in zip(a, b))


CHECKS = {
    'toc': lambda t: [f'Chapter{i} at {2 + 3 * i}' in t for i in range(5)] + ['SIGNAL 5' in t, 'PAGE16/16' in t],
    'order': lambda t: ['ORDER before beforeParsed:11 filter afterParsed:kept afterRendered:true afterPreview' in t, 'DROPPED' not in t],
    'manual': lambda t: ['LINKED FROMSTRING STYLED' in t, 'HIDDEN' not in t, 'RESOLVED true' in t],
    'config': lambda t: [t.count('FROMTEMPLATE') == 1, 'DONE undefined' in t],
    'defaults': lambda t: [near(corner('defaults'), [612, 792, 72, 72])],
    'own-page': lambda t: [near(corner('own-page'), [420, 595, 57, 57])],
    'nodes': lambda t: ['LISTENER' in t, 'c80000' in colours('nodes'), '0000c8' in colours('nodes')],
    # A5 is 420 by 595 points and 30 mm are 85.
    'anchor': lambda t: [near(word('anchor', 'RIGHT')[:2], [2, 335]), near(word('anchor', 'LOW')[:2], [1, 420]),
                         word('anchor', 'LOW')[2] > 580, abs(word('anchor', 'FOOT')[3] - word('anchor', 'RIGHT')[3]) < 0.5],
    'body': lambda t: [colours('body') and 'ffffff' not in colours('body'), word('body', 'END')[0] == 1, 525 < word('body', 'END')[2] < 540],
    'min-height': lambda t: [run('pdfinfo', f'{root}/min-height.pdf').decode().count('Pages:           3\n') == 1],
    'wide': lambda t: [any(abs(float(b) - float(a) - 20) < 5 for a, b in re.findall(r'yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">WIDE', run('pdftotext', '-bbox', f'{root}/wide.pdf', '-').decode()))],
    'one-page': lambda t: [run('pdfinfo', f'{root}/one-page.pdf').decode().count('Pages:           1\n') == 1],
    'left-out': lambda t: [w in t for w in ('finalizePage', 'renderNode', 'onDeclaration', 'event1', 'number of pages')],
}
wrong = 0
for name, check in CHECKS.items():
    try:
        result = check(text(name))
    except (subprocess.CalledProcessError, AttributeError) as error:
        result = [False, str(error)]
    wrong += not all(result)
    print(f'{name:10} {"right" if all(result) else "WRONG"} {result}')
sys.exit(wrong > 0)
