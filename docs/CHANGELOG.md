### Changelog

- 2026-12-02 v0.1.0: 項目建立 — 用戶 Windows 現役腳本複製入 src (原名不改), uv 項目骨架與 .venv 建成, docs 五件套初稿; 代碼本體未改一字
- 2026-12-02 v0.2.0: 全面修復與發布 — 密鑰改走環境變量或項目 .env (代碼零密鑰); 刪除 reasoning 回傳邏輯並加 think 剝除; 雙模式重寫 (代碼判定模式: 字典模式固定條目結構帶例句, 翻譯模式只出純譯文); max_tokens 與超時按輸入長度放寬; 模型定版 qwen/qwen3.8-flash 首選加 google/gemini-2.5-flash-lite 備選 (均對官方列表核實); 新增 23 例單元測試全綠; 五例真實往返實測全過; 發布至 GitHub 私有倉 winmuseai/tr-openrouter-goldendict-ng

- 2026-12-02 v0.2.1: .env 查找補上腳本同目錄一路 (扁平部署也能讀到); 已部署到用戶 Apps/GoldenDict-ng 同步夾 (含 .env), 原件存 archive/
- 2026-12-04 v0.2.2: API key 加載統一為 .env 一種 (與姊妹項目 bailian-asr-adapter v1.0.2 同口徑): 只讀 .env 文件裏的 OPENROUTER_API_KEY 一行 (先腳本同目錄, 再項目根目錄), 不再讀環境變量, 無第二來源; 22 例單元測試全綠
