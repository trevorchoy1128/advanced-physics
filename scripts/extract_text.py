"""從每冊完整版 PDF 抽出目錄（書籤）和每頁文字，存入 cache/text/<slug>.json。

  {"sha": PDF 的 sha256, "pages": 總頁數, "outline": [...], "text": [每頁文字]}

這一步需要 pypdf（pip install pypdf），而且很慢，所以結果會提交到 repo：
網站建置（scripts/build_site.py，在 Vercel 上執行）只讀這些檔案，不用再開 PDF。
PDF 沒有改動（sha 相同）就跳過。GitHub Actions 會在 PDF 改動後自動執行並提交結果。
"""
import glob, hashlib, json, os, re
from concurrent.futures import ProcessPoolExecutor
import pypdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'cache', 'text')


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


def outline(reader):
    """頂層書籤（前言、各章、附錄），每項附第一層子書籤（各節）。"""
    tops = []
    items = list(reader.outline)
    for k, x in enumerate(items):
        if isinstance(x, list):
            continue
        entry = {'t': x.title.strip(), 'p': reader.get_destination_page_number(x) + 1, 's': []}
        if k + 1 < len(items) and isinstance(items[k + 1], list):
            for y in items[k + 1]:
                if not isinstance(y, list):
                    entry['s'].append({'t': y.title.strip(), 'p': reader.get_destination_page_number(y) + 1})
        tops.append(entry)
    return tops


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
        old = None
        if os.path.exists(dst):
            try:
                old = json.load(open(dst, encoding='utf-8'))
            except Exception:
                old = None
        if old and old.get('sha') == s and 'outline' in old:
            print('skip', slug)
            continue
        r = pypdf.PdfReader(pdf)
        n = len(r.pages)
        old_text = old and (old.get('text') or (old['pages'] if isinstance(old.get('pages'), list) else None))
        if old and old.get('sha') == s and old_text:
            text = old_text  # 只缺目錄：不用重新抽文字
        else:
            jobs = [(pdf, a, min(a + 50, n)) for a in range(0, n, 50)]
            text = []
            with ProcessPoolExecutor(workers) as ex:
                for part in ex.map(pages_of, jobs):
                    text.extend(part)
        data = {'sha': s, 'pages': n, 'outline': outline(r), 'text': text}
        with open(dst, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        print('done', slug, n, flush=True)


if __name__ == '__main__':
    main()
