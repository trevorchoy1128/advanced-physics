#!/usr/bin/env python3
"""用法：python3 tools/check.py N
檢查第 N 章原始檔與編譯紀錄：
  1. \\SI / \\si 內出現字面斜線「/」
  2. 數學模式中的 a/b 斜線分數（含指數）；文字中的 km/h 之類斜線單位
  3. 每個 \\section 之前（跳過註解行與空行）必須是 \\clearpage
  4. example / solbox / definition 等框內出現 \\label
  5. 編譯紀錄：Overfull hbox > 5pt、未定義引用、重複標籤、tcolorbox 過高
  6. \\kw 數量、例題與 solbox 數量、習題數量（資訊）
"""
import re, sys, glob, os

N = int(sys.argv[1])
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = glob.glob(os.path.join(root, 'chapters', f'{N:02d}-*.tex'))[0]
lines = open(src, encoding='utf-8').read().split('\n')
problems = []

def strip_comment(s):
    return re.sub(r'(?<!\\)%.*', '', s)

# 1. slash in \SI / \si
for i, l in enumerate(lines, 1):
    s = strip_comment(l)
    for m in re.finditer(r'\\(?:SI|si|num|SIrange)\s*(\[[^\]]*\])?\{[^}]*\}(\{[^}]*\})?', s):
        if '/' in m.group(0):
            problems.append((i, '單位含斜線', m.group(0)))
    if '\\SIrange' in s:
        problems.append((i, 'SIrange 會輸出英文 to', s.strip()[:80]))

# 2. slash fractions in math
math_re = re.compile(r'\$\$(.+?)\$\$|\$(.+?)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]', re.S)
text = '\n'.join(strip_comment(l) for l in lines)
text = re.sub(r'\\\\\[[^\]]*\]', lambda m: ' '*len(m.group(0)), text)
envs = re.compile(r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}(.+?)\\end\{\1\}', re.S)
def lineno(pos):
    return text.count('\n', 0, pos) + 1
def check_math(body, pos):
    b = re.sub(r'\\(?:text|mathrm|textrm|mbox)\{[^{}]*\}', '', body)
    b = re.sub(r'\\url\{[^}]*\}', '', b)
    if re.search(r'[\w\)\}\]]\s*/\s*[\w\(\\{]', b):
        problems.append((lineno(pos), '數學模式斜線分數', body.strip()[:90]))
for m in math_re.finditer(text):
    body = next(g for g in m.groups() if g is not None)
    check_math(body, m.start())
for m in envs.finditer(text):
    check_math(m.group(2), m.start())
# text slash units like km/h, m/s, J/K, kg/m3
for i, l in enumerate(lines, 1):
    s = strip_comment(l)
    s2 = re.sub(r'\$[^$]*\$', '', s)
    s2 = re.sub(r'https?://\S+', '', s2)
    if re.search(r'\b(k?m|s|J|K|kg|W|N|mol|Pa|h|g|L|cm|mm)\s*/\s*(h|s|K|kg|m|mol|m\^?[23]|L|cm|min)\b', s2):
        problems.append((i, '文字斜線單位', s.strip()[:90]))

# 3. \clearpage before \section
for i, l in enumerate(lines):
    if re.match(r'\s*\\section\*?\{', l):
        j = i - 1
        while j >= 0 and (lines[j].strip() == '' or lines[j].strip().startswith('%')):
            j -= 1
        if j < 0 or '\\clearpage' not in lines[j]:
            problems.append((i + 1, '\\section 前沒有 \\clearpage', l.strip()[:60]))

# 4. \label inside boxes
box = None
for i, l in enumerate(lines, 1):
    s = strip_comment(l)
    m = re.search(r'\\begin\{(example|solbox|definition|keyidea|think|simplebox|physmeaning|mathnote|history|bridge)\}', s)
    if m: box = m.group(1)
    if box and '\\label' in s and box in ('example', 'solbox'):
        problems.append((i, f'{box} 框內有 \\label', s.strip()[:60]))
    if box and re.search(r'\\end\{' + box + r'\}', s): box = None

# 5. log
log = os.path.join(root, 'build', f'ch{N}', f'ch{N}.log')
if os.path.exists(log):
    L = open(log, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'Overfull \\hbox \((\d+\.?\d*)pt too wide\)[^\n]*lines? (\d+)', L):
        if float(m.group(1)) > 5:
            problems.append((int(m.group(2)), f'Overfull hbox {m.group(1)}pt', ''))
    for m in re.finditer(r"Reference `([^']+)' on page (\d+) undefined", L):
        problems.append((0, '未定義引用', m.group(1) + ' p.' + m.group(2)))
    for m in re.finditer(r"Label `([^']+)' multiply defined", L):
        problems.append((0, '重複標籤', m.group(1)))
    for m in re.finditer(r'Package tcolorbox Warning[^\n]*\n?[^\n]*', L):
        problems.append((0, 'tcolorbox 警告', m.group(0).replace('\n', ' ')[:120]))
    for m in re.finditer(r'Overfull \\vbox \((\d+\.?\d*)pt too high\)', L):
        if float(m.group(1)) > 2:
            problems.append((0, f'Overfull vbox {m.group(1)}pt（可能有框比一頁還高）', ''))
else:
    print('（尚未編譯，略過紀錄檢查）')

body = '\n'.join(lines)
BS = chr(92)
nsec = len(re.findall(r'^[^%]*' + re.escape(BS) + 'section', body, re.M))
print('kw:', body.count(BS+'kw{'), ' 例題:', body.count(BS+'begin{example}'), ' solbox:', body.count(BS+'begin{solbox}'),
      ' symlist:', body.count(BS+'begin{symlist}'), ' section:', nsec, ' tikz圖:', body.count(BS+'begin{tikzpicture}'))
if problems:
    print(f'共 {len(problems)} 個問題：')
    for p in problems[:200]:
        print(f'  line {p[0]}: [{p[1]}] {p[2]}')
    sys.exit(1)
print('檢查通過')
