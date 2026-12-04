### tr-openrouter-goldendict-ng

- GoldenDict-ng 的外部翻譯程序: 接收 GoldenDict 傳入的查詢詞, 經 OpenRouter 大模型翻譯後把結果交回 GoldenDict 顯示
- 單字查詢: 給音標, 詞性與詳細釋義; 短語與句子: 直接給精準譯文, 不加解釋
- 模型帶優先級列表, 首選失敗自動切備選; 請求超時 8 秒
- 種子來源: 用戶 Windows 上現役腳本 (Cloud/Apps/GoldenDict-ng/tr_openrouter_GoldenDict-ng.py), 2026-12-02 複製入場, 原件不動
