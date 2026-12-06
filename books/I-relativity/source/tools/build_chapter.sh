#!/bin/bash
# 用法：tools/build_chapter.sh N   （在 source/ 目錄執行）→ build/chN/chN.pdf
# 本機預覽用：沙盒沒有 ctex，使用 ../shim/ctexbook.cls
set -e
N=$1
ROOT=$(cd "$(dirname "$0")/.." && pwd)
F=$(ls "$ROOT"/chapters/$(printf '%02d' $N)-*.tex | head -1)
B="$ROOT/build/ch$N"; mkdir -p "$B"
cat > "$B/ch$N.tex" <<TEX
\documentclass[a4paper,11pt,openany,fontset=none,zihao=-4]{ctexbook}
\setCJKmainfont{Noto Serif CJK TC}[BoldFont = Noto Serif CJK TC Bold]
\input{preamble}
\makeatletter\renewcommand{\@pnumwidth}{2.4em}\renewcommand{\@tocrmarg}{3.2em}\makeatother
\postdisplaypenalty=5000
\begin{document}
\mainmatter
\setcounter{chapter}{$((N-1))}
\input{$F}
\end{document}
TEX
export TEXINPUTS="$ROOT:$ROOT/../shim:"
cd "$B"
for i in 1 2; do xelatex -interaction=nonstopmode -halt-on-error "ch$N.tex" > "ch$N.stdout" 2>&1 || { echo "COMPILE ERROR (pass $i)"; grep -n -A5 '^!' "ch$N.log" | head -40; exit 1; }; done
P=$(pdfinfo "ch$N.pdf" | awk '/Pages/{print $2}')
echo "OK: $B/ch$N.pdf  pages=$P"
