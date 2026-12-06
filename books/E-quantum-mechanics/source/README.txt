量子力學入門講義（第一冊）— 使用說明
==========================================

一、檔案結構
- main.tex ............ 主檔（Overleaf 用，ctexbook + XeLaTeX）
- preamble.tex ........ 樣式、框、巨集（全書共用）
- chapters/ ........... 各章原始檔
    00-preface.tex、01-origins.tex … 12-approximations-outlook.tex
    appendix.tex（附錄 A–E）、glossary.tex（附錄 F 中英詞彙表，由程式自動產生）
- WRITING-GUIDE.md .... 撰寫要求（之後新增內容時請依照）

二、在 Overleaf 編譯
1. New Project → Upload Project → 選擇 zip
2. Menu → Compiler 改為 XeLaTeX（必須）
3. 注意：全書約 1160 頁、數百幅圖。Overleaf 有編譯時間上限，
   一次編譯整本書很可能會超時。
   解決方法：只編譯想看或想修改的章節——在 main.tex 中，
   把不需要的 \input{chapters/...} 行前面加上 % 暫時關掉即可。
   （完整的列印版 PDF 已另外附上，不需要在 Overleaf 產生。）

三、新增內容時
- 每節開頭加 \clearpage；分數一律用 \frac（字體大小已在 preamble 自動處理）
- 每條公式後用 symlist 說明符號
- 新名詞用 \kw{中文}{English}；之後重新產生詞彙表：
  在專案根目錄執行  python3 tools/make_glossary.py
