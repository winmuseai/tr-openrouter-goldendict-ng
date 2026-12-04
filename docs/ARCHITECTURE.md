### Architecture

- 單文件標準庫實現 (src/tr_openrouter_GoldenDict-ng.py): sys, json, urllib, re, 零第三方依賴
- 入口契約: 查詢詞經 argv 或 stdin 傳入; 空輸入直接退出, 不發請求
- 出口契約: 譯文或釋義以文本印到 stdout, 由 GoldenDict 接收顯示
- 運行環境: uv 管理的項目 .venv, Python 3.12+; 本機實測 Python 3.13.5
