冊A 物理數學方法（版本 2.0，全書 20 章）— Overleaf 使用說明
1. Overleaf → New Project → Upload Project → 選擇 物理數學方法_Overleaf.zip
2. 左上 Menu → Compiler 改為 XeLaTeX（必須，否則中文無法編譯）
3. 全書約 1500 頁，Overleaf 一次編譯整本可能超時：在 main.tex 把不需要的 \input{chapters/...} 行前面加 % 暫時關掉即可。
檔案結構：main.tex（主檔）/ preamble.tex（樣式與自訂指令）/ chapters/（各章，檔名前兩位數字＝章號）
讀者程度：只需中學代數；微分在第 4 章、積分在第 7 章、矩陣在第 13 章從零講起。
所有文字框都不會跨頁（preamble 設為 unbreakable）。
