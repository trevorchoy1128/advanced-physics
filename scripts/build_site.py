"""產生網站到 _site/。

讀取：books.yml、books/<slug>/ 內的完整版 PDF 和 LaTeX 原始檔、.cache/text/（extract_text.py 的輸出）
輸出：
  _site/                 site/ 內的網頁檔
  _site/pdf/<slug>.pdf   各冊 PDF（英文檔名，網址較乾淨）
  _site/data/books.json  各冊資料、章節目錄（含頁碼）
  _site/data/glossary.json  跨冊中英詞彙表（含首次出現頁碼）
  _site/data/text/<slug>.json  每頁文字（書內全文搜尋）
"""
import glob, json, os, re, shutil
import pypdf, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '_site')
CACHE = os.path.join(ROOT, '.cache', 'text')


def tex_arg(s, i):
    """從 s[i]（應為 '{'）讀一個 {...}，回傳 (內容, 結束位置)。"""
    while s[i].isspace():
        i += 1
    if s[i] != '{':
        raise ValueError
    d = 0
    j = i
    while True:
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == '{':
            d += 1
        elif c == '}':
            d -= 1
            if d == 0:
                return s[i + 1:j], j + 1
        j += 1


def plain(t):
    """把簡單的 LaTeX 變成純文字（只用於詞彙表顯示）。"""
    t = t.replace('---', '—').replace('--', '–').replace('~', ' ')
    t = re.sub(r'\\(?:textit|textbf|emph|text|mathrm|mathbf|bm|boldsymbol|operatorname)\s*\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\\([,;:! ])', ' ', t)
    greek = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'varepsilon': 'ε',
             'theta': 'θ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'pi': 'π', 'rho': 'ρ', 'sigma': 'σ',
             'tau': 'τ', 'phi': 'φ', 'varphi': 'φ', 'omega': 'ω', 'psi': 'ψ', 'chi': 'χ', 'eta': 'η',
             'Delta': 'Δ', 'Omega': 'Ω', 'Psi': 'Ψ', 'Phi': 'Φ', 'Gamma': 'Γ', 'Lambda': 'Λ', 'hbar': 'ħ',
             'nabla': '∇', 'partial': '∂', 'infty': '∞', 'times': '×', 'cdot': '·', 'to': '→'}
    t = re.sub(r'\\([A-Za-z]+)', lambda m: greek.get(m.group(1), ''), t)
    t = t.replace('$', '').replace('{', '').replace('}', '').replace('^', '').replace('_', '')
    return ' '.join(t.split())


def outline(pdf_path):
    r = pypdf.PdfReader(pdf_path)
    tops = []
    items = list(r.outline)
    for k, x in enumerate(items):
        if isinstance(x, list):
            continue
        entry = {'t': x.title.strip(), 'p': r.get_destination_page_number(x) + 1, 's': []}
        if k + 1 < len(items) and isinstance(items[k + 1], list):
            for y in items[k + 1]:
                if not isinstance(y, list):
                    entry['s'].append({'t': y.title.strip(), 'p': r.get_destination_page_number(y) + 1})
        tops.append(entry)
    return tops, len(r.pages)


def chapter_files(src):
    """依 main.tex 的 \\input 次序列出章節檔：[(章號或 'A', 路徑)]。"""
    main = open(os.path.join(src, 'main.tex'), encoding='utf-8').read()
    main = re.sub(r'(?<!\\)%.*', '', main)
    out = []
    for m in re.finditer(r'\\input\{chapters/([^}]+)\}', main):
        name = m.group(1)
        path = os.path.join(src, 'chapters', name + ('' if name.endswith('.tex') else '.tex'))
        if re.match(r'\d\d-', name):
            n = int(name[:2])
            if n > 0:
                out.append((n, path))
        elif name.startswith('appendix'):
            out.append(('A', path))
    return out


def glossary_terms(src):
    terms = {}
    for tag, path in chapter_files(src):
        if not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8').read()
        s = re.sub(r'(?<!\\)%.*', '', s)
        for m in re.finditer(r'\\kw\s*\{', s):
            try:
                zh, k = tex_arg(s, m.end() - 1)
                en, _ = tex_arg(s, k)
            except Exception:
                continue
            zh, en = plain(zh), plain(en)
            key = re.sub(r'\s+', '', zh)
            if zh and en and key not in terms:
                terms[key] = (zh, en, tag)
    return terms


def main():
    books = yaml.safe_load(open(os.path.join(ROOT, 'books.yml'), encoding='utf-8'))
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'site'), OUT)
    os.makedirs(os.path.join(OUT, 'pdf'))
    os.makedirs(os.path.join(OUT, 'data', 'text'))

    glossary = []
    for b in books:
        folder = os.path.join(ROOT, 'books', b['slug'])
        pdfs = glob.glob(os.path.join(folder, '*_完整版.pdf'))
        b['needs'] = b.get('needs') or []
        if not pdfs:
            b['pdf'] = None
            continue
        pdf = pdfs[0]
        b['filename'] = os.path.basename(pdf)
        b['pdf'] = 'pdf/' + b['slug'] + '.pdf'
        b['size'] = os.path.getsize(pdf)
        shutil.copy(pdf, os.path.join(OUT, b['pdf']))

        tops, npages = outline(pdf)
        src = os.path.join(folder, 'source')
        chs = chapter_files(src)
        nch = sum(1 for t, _ in chs if t != 'A')
        b['pages'] = npages
        b['preface'] = tops[0] if tops else None
        b['chapters'] = [dict(n=i + 1, **t) for i, t in enumerate(tops[1:1 + nch])]
        b['appendix'] = tops[1 + nch:]
        for c in b['chapters'] + b['appendix']:
            c.setdefault('s', [])

        # 每頁文字
        text_pages = None
        cache = os.path.join(CACHE, b['slug'] + '.json')
        if os.path.exists(cache):
            text_pages = json.load(open(cache, encoding='utf-8'))['pages']
            json.dump(text_pages, open(os.path.join(OUT, 'data', 'text', b['slug'] + '.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, separators=(',', ':'))
            b['text'] = True
        squashed = [re.sub(r'\s+', '', t) for t in text_pages] if text_pages else None

        # 詞彙表：找出首次出現的頁
        starts = [c['p'] for c in b['chapters']]
        app_start = b['appendix'][0]['p'] if b['appendix'] else npages
        for key, (zh, en, tag) in glossary_terms(src).items():
            if tag == 'A':
                lo, hi = app_start, npages
            else:
                lo = starts[tag - 1] if tag - 1 < len(starts) else 1
                hi = starts[tag] if tag < len(starts) else app_start
            page = lo
            if squashed:
                for p in range(lo, min(hi + 1, npages + 1)):
                    if key in squashed[p - 1]:
                        page = p
                        break
            glossary.append([zh, en, b['code'], tag, page])

    json.dump(books, open(os.path.join(OUT, 'data', 'books.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    json.dump(glossary, open(os.path.join(OUT, 'data', 'glossary.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print('books', len(books), 'terms', len(glossary))


if __name__ == '__main__':
    main()
