# Advanced Physics 物理講義系列

從零開始（只需中學代數）到大學進階物理的自學講義。繁體中文，重要名詞附英文。

## 各冊

| 冊 | 名稱 | 資料夾 | 狀態 |
|---|---|---|---|
| A | 物理數學方法 | [`books/A-math-methods`](books/A-math-methods) | v2.0，20 章 |
| B | 力學 | [`books/B-mechanics`](books/B-mechanics) | v1.0，12 章 |
| B2 | 振動與波動 | [`books/B2-oscillations-waves`](books/B2-oscillations-waves) | v1.0，8 章 |
| C | 熱學 | [`books/C-thermal`](books/C-thermal) | v1.0，10 章 |
| D | 電磁學與光學 | [`books/D-em-optics`](books/D-em-optics) | v1.0，17 章 |
| E | 量子力學講義 | [`books/E-quantum-mechanics`](books/E-quantum-mechanics) | v1.0，12 章 |
| F | 古典力學（進階） | [`books/F-advanced-mechanics`](books/F-advanced-mechanics) | v1.0，13 章 |
| G | 熱力學與統計物理 | — | 未開始 |
| H | 電動力學 | [`books/H-electrodynamics`](books/H-electrodynamics) | v1.0，12 章 |
| I | 相對論 | [`books/I-relativity`](books/I-relativity) | v1.0，12 章 |

每冊資料夾內：

- `*_完整版.pdf` — 全書 PDF
- `*_大綱.md` — 全書大綱（部分冊有）
- `source/` — LaTeX 原始檔（`main.tex`、`preamble.tex`、`chapters/`、`tools/`）

## 其他文件

- [`docs/物理學習路線圖.md`](docs/物理學習路線圖.md) — 學習順序與各冊關係
- [`docs/物理筆記撰寫要求.md`](docs/物理筆記撰寫要求.md) — 寫作與排版規則
- `misc/` — 零散題目

## 編譯

在任一冊的 `source/` 資料夾執行：

```
latexmk -xelatex main.tex
```

需要 XeLaTeX（TeX Live 2024 以上）。編譯產物（`.aux`、`.log`、`.synctex.gz` 等）已列入 `.gitignore`。

## 網站

網站由 Vercel 從這個 repo 自動部署（設定在 `vercel.json`）：

- `site/` — 網頁（書架、學習路線圖、PDF 閱讀器、詞彙表）
- `books.yml` — 各冊清單；新增一冊時在這裡加一段
- `scripts/extract_text.py` — 從 PDF 抽出目錄和每頁文字到 `cache/text/`（需要 pypdf，較慢）。PDF 改動後由 GitHub Actions 自動執行並提交
- `scripts/build_site.py` — 產生 `_site/`（Vercel 的建置指令，只用 Python 標準庫）
