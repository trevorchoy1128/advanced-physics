#!/bin/bash
# 用法：tools/render.sh N a b  → build/chN/render/pA-B.png（逐頁拼圖，每張最多 6 頁）與單頁 png
ROOT=$(cd "$(dirname "$0")/.." && pwd); N=$1; A=$2; Bp=$3
D="$ROOT/build/ch$N/render"; mkdir -p "$D"; rm -f "$D"/pg-*.png
pdftoppm -r 70 -f $A -l $Bp -png "$ROOT/build/ch$N/ch$N.pdf" "$D/pg"
ls "$D"/pg-*.png | sort | sed -n "1,200p" > /dev/null
i=$A
while [ $i -le $Bp ]; do
  j=$((i+5)); [ $j -gt $Bp ] && j=$Bp
  files=""; for k in $(seq $i $j); do f=$(ls "$D"/pg-*.png | grep -E "pg-0*$k\.png$"); files="$files $f"; done
  montage $files -tile 3x2 -geometry +4+4 "$D/p$i-$j.png" 2>/dev/null || convert $files +append "$D/p$i-$j.png"
  echo "$D/p$i-$j.png"
  i=$((j+1))
done
