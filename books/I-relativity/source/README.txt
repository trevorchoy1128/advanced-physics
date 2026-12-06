冊 I《相對論》— 使用說明
==========================================

一、檔案結構
- main.tex ............ 主檔（Overleaf 用，ctexbook + XeLaTeX）
- preamble.tex ........ 樣式、框、巨集（與《量子力學講義》《物理數學方法》《力學》《振動與波動》《熱學》共用；冊D 另加 circuitikz（電路圖））
- chapters/ ........... 各章原始檔
    00-preface.tex（前言與全書大綱）
    01-speed-of-light.tex … 12-gravitational-waves-cosmology.tex（第 1–12 章）
    appendix.tex（附錄 A–E）、glossary.tex（附錄 F 中英詞彙表，由程式自動產生）
- tools/make_glossary.py  由 \kw{中文}{English} 自動產生詞彙表：在專案根目錄執行 python3 tools/make_glossary.py
- tools/split_box.py      把超過一頁的文字框拆成幾個「（續）」框
- tools/check.py、build_chapter.sh、render*.sh  逐章檢查與預覽用（Claude 使用，可忽略）

二、在 Overleaf 編譯
1. New Project → Upload Project → 選擇 zip
2. Menu → Compiler 改為 XeLaTeX（必須）
3. 編譯兩次，交叉引用（圖號、式號）才會正確。
4. 全書約 1300 頁、數百幅圖，Overleaf 一次編譯整本書很可能超時。
   解決方法：只編譯想看的章節——在 main.tex 中把不需要的 \input{chapters/...} 行前面加上 % 暫時關掉。
   （完整的 PDF 已另外附上，不需要在 Overleaf 產生。）

二之二、在本機（VS Code + TeX Live）編譯
- 在 source 資料夾執行：latexmk -xelatex main.tex（或 xelatex main.tex 執行兩次）
- 整本書編譯約需數分鐘。

三、撰寫規則（詳見《物理筆記撰寫要求.md》）
- 每節開頭加 \clearpage；分數一律用 \frac；單位用 siunitx 的 \per 寫法
  （例如 \SI{3}{\metre\per\second}，不要寫 \SI{3}{m/s}，否則會印出斜線）
- 每條公式後用 symlist 說明符號；新名詞用 \kw{中文}{English}
- 所有文字框不可跨頁（preamble 已設定 unbreakable）
- 標籤前綴：sec:iN- / eq:iN- / fig:iN-
- 時空間隔約定：Δs² = −c²Δt² + Δx² + Δy² + Δz²（− + + +）；m 一律指不變質量
