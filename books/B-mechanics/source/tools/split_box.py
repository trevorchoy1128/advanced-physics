# 用法: python3 tools/split_box.py 檔案 環境名 標題關鍵字 [分成幾段]
# 把一個太高（超過一頁）的文字框拆成幾個獨立的框，後面的框標題加「（續）」
import sys, re
path, env, key = sys.argv[1], sys.argv[2], sys.argv[3]
parts = int(sys.argv[4]) if len(sys.argv) > 4 else 2
s = open(path).read()

def read_group(s, i, o, c):
    d = 0; j = i
    while True:
        ch = s[j]
        if ch == '\\': j += 2; continue
        if ch == o: d += 1
        elif ch == c:
            d -= 1
            if d == 0: return j + 1
        j += 1

found = None
for m in re.finditer(r'\\begin\{%s\}' % env, s):
    i = m.end(); args = []
    while i < len(s) and s[i] in '[{':
        j = read_group(s, i, s[i], ']' if s[i] == '[' else '}')
        args.append(s[i:j]); i = j
    if key in ''.join(args):
        found = (m.start(), i, args); break
if not found: sys.exit('box not found: %s %s' % (env, key))
b0, body0, args = found
# 找對應的 \end{env}
d = 0; k = body0
for mm in re.finditer(r'\\(begin|end)\{%s\}' % env, s[body0:]):
    if mm.group(1) == 'begin': d += 1
    else:
        if d == 0: end = body0 + mm.start(); break
        d -= 1
body = s[body0:end]
# 候選切點：在最外層（不在任何環境、\[ \]、大括號內）的空行，或 \sollabel 前
cands = []
depth_env = 0; depth_br = 0; inmath = False; i = 0
while i < len(body):
    if env == 'solbox' and body.startswith('\\sollabel{', i) and i > 20 and depth_env == 0 and depth_br == 0 and not inmath:
        cands.append(i)
    if body.startswith('\\begin{', i): depth_env += 1
    elif body.startswith('\\end{', i): depth_env -= 1
    elif body.startswith('\\[', i): inmath = True
    elif body.startswith('\\]', i): inmath = False
    elif body[i] == '\\': i += 2; continue
    elif body[i] == '{': depth_br += 1
    elif body[i] == '}': depth_br -= 1
    elif body[i] == '%':
        nl = body.find('\n', i); i = nl if nl > 0 else len(body); continue
    if depth_env == 0 and depth_br == 0 and not inmath:
        if body.startswith('\n\n', i) and i > 20:
            cands.append(i + 1)
    i += 1
if env != 'solbox' and not cands:
    # 退而求其次：最外層 \par 或段落
    pass
if not cands: sys.exit('no split point')
L = len(body); cuts = []
for p in range(1, parts):
    target = L * p / parts
    c = min(cands, key=lambda x: abs(x - target))
    if c not in cuts: cuts.append(c)
cuts.sort()
# 組出續框的開頭
if env == 'solbox':
    head = '\\begin{solbox}%s{%s（續）}' % (args[0], args[1][1:-1])
else:
    title = args[0][1:-1] if args and args[0].startswith('[') else ''
    head = '\\begin{%s}[%s（續）]' % (env, title) if title else '\\begin{%s}[（續）]' % env
    if env in ('example', 'definition'):
        head = '\\addtocounter{tcb@cnt@%s}{-1}' % env + head
pieces = []; last = 0
for c in cuts:
    pieces.append(body[last:c].rstrip() + '\n\\end{%s}\n' % env + head + '\n')
    last = c
pieces.append(body[last:])
s = s[:body0] + ''.join(pieces) + s[end:]
open(path, 'w').write(s)
print('split %s [%s] into %d boxes' % (env, key, len(cuts) + 1))
