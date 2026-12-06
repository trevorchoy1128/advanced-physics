#!/bin/bash
# 用法：tools/render_page.sh N p → 高解析度單頁 build/chN/render/page-p.png
ROOT=$(cd "$(dirname "$0")/.." && pwd); N=$1; P=$2
D="$ROOT/build/ch$N/render"; mkdir -p "$D"
pdftoppm -r 110 -f $P -l $P -png -singlefile "$ROOT/build/ch$N/ch$N.pdf" "$D/page-$P"
echo "$D/page-$P.png"
