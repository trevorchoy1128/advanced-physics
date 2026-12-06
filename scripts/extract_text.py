"""把每冊完整版 PDF 的每一頁文字抽出來（供全文搜尋與詞彙表頁碼用）。

輸出 .cache/text/<slug>.json：{"sha": PDF 的 sha256, "pages": [每頁文字]}
若 PDF 沒有改動（sha 相同）就跳過，所以只有新的或改過的冊才會重新抽取。
"""
import glob, hashlib, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import pypdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.cache', 'text')

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def clean(t):
    t = re.sub(r'[ \t]+', ' ', t or '')
    t = re.sub(r'\s*\n\s*', '\n', t)
    return t.strip()

def pages_of(args):
    path, start, end = args
    r = pypdf.PdfReader(path)
    out = []
    for i in range(start, end):
        try:
            out.append(clean(r.pages[i].extract_text()))
        except Exception:
            out.append('')
    return out

def main():
    os.makedirs(OUT, exist_ok=True)
    workers = os.cpu_count() or 2
    for pdf in sorted(glob.glob(os.path.join(ROOT, 'books', '*', '*_完整版.pdf'))):
        slug = os.path.basename(os.path.dirname(pdf))
        dst = os.path.join(OUT, slug + '.json')
        s = sha(pdf)
        if os.path.exists(dst):
            try:
                if json.load(open(dst, encoding='utf-8')).get('sha') == s:
                    print('skip', slug); continue
            except Exception:
                pass
        n = len(pypdf.PdfReader(pdf).pages)
        step = 50
        jobs = [(pdf, a, min(a + step, n)) for a in range(0, n, step)]
        pages = []
        with ProcessPoolExecutor(workers) as ex:
            for part in ex.map(pages_of, jobs):
                pages.extend(part)
        json.dump({'sha': s, 'pages': pages}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
        print('done', slug, n, flush=True)

if __name__ == '__main__':
    main()
