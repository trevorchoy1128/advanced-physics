# 從各章 \kw{中文}{English} 自動產生中英詞彙表 chapters/glossary.tex
import re, glob, os
files = sorted(glob.glob('chapters/[0-9][0-9]-*.tex')) + ['chapters/appendix.tex']
def args(s, i):
    # 從 s[i] 讀一個 {...}，回傳 (內容, 結束位置)
    while s[i].isspace(): i += 1
    assert s[i] == '{'
    d = 0; j = i
    while True:
        c = s[j]
        if c == '\\': j += 2; continue
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return s[i+1:j], j+1
        j += 1
entries = {}
for f in files:
    base = os.path.basename(f)
    if base.startswith('00'): continue
    tag = '附錄' if base.startswith('appendix') else str(int(base[:2]))
    s = open(f).read()
    s = re.sub(r'(?<!\\)%.*', '', s)
    for m in re.finditer(r'\\kw\s*\{', s):
        try:
            zh, k = args(s, m.end()-1)
            en, _ = args(s, k)
        except Exception:
            continue
        zh = zh.strip(); en = ' '.join(en.split())
        if not zh or not en: continue
        key = re.sub(r'\s+', '', zh)
        if key not in entries:
            entries[key] = (zh, en, tag)
def sortkey(e):
    t = re.sub(r'\\[a-zA-Z]+|\$[^$]*\$|[^A-Za-z ]', '', e[1]).strip().lower()
    return (t or 'zzz', e[0])
rows = sorted(entries.values(), key=sortkey)
out = [r"""\chapter{中英詞彙表}
\label{app-glossary}

本表收錄全書以「\textbf{中文}（\textit{English}）」形式標出的專有名詞，依英文字母排序。
「首次出現」一欄標明該名詞第一次出現的章（附錄則標「附錄」），方便回頭查閱。

\begingroup\small
\renewcommand{\arraystretch}{1.15}
\begin{longtable}{@{}>{\raggedright\arraybackslash}p{6.2cm} >{\raggedright\arraybackslash}p{6.0cm} c@{}}
\toprule
\textbf{English} & \textbf{中文} & \textbf{首次出現} \\
\midrule
\endfirsthead
\toprule
\textbf{English} & \textbf{中文} & \textbf{首次出現} \\
\midrule
\endhead
\bottomrule
\endfoot"""]
letter = None
for zh, en, tag in rows:
    t = re.sub(r'\\[a-zA-Z]+|\$[^$]*\$|[^A-Za-z]', '', en)
    L = t[0].upper() if t else '#'
    if L != letter:
        letter = L
        out.append(r"\multicolumn{3}{@{}l}{\textbf{\color{qmblue}%s}} \\*" % L)
    tagtxt = tag if tag == '附錄' else f'第 {tag} 章'
    out.append(r"\textit{%s} & %s & %s \\" % (en, zh, tagtxt))
out.append(r"\end{longtable}" + "\n" + r"\endgroup")
open('chapters/glossary.tex', 'w').write('\n'.join(out) + '\n')
print(len(rows), 'entries')
