### Plan

- [x] 項目落格: 腳本複製入 src, AGENTS.md 複製到根目錄, uv 環境建成, 編譯與空輸入運行驗證通過 (2026-12-02)
- [x] 密鑰加載統一 (2026-12-04, v0.2.2): API key 改為只認 .env 一種 (腳本同目錄優先, 次項目根目錄), 環境變量 OPENROUTER_API_KEY 不再讀取; 與 bailian-asr-adapter v1.0.2 同口徑
- [x] 項目檢查 (2026-12-02): 全文讀完, 問題清單如下方 Findings
- [x] 密鑰治理 (2026-12-02): API key 已由代碼硬編碼改為先讀環境變量 OPENROUTER_API_KEY, 再讀項目根目錄 .env (stdlib 解析); 原 key 已轉入項目 .env (權限 600, .gitignore 排除, 不入 git); 代碼只留 .env.example
- [x] 修跑偏元兇 (2026-12-02): 「content 為空就回傳 reasoning」的邏輯已整段刪除; 回覆一律經 clean_content 剝除 think 標籤, 清空後跌落下一個模型; max_tokens 按輸入長度放寬 (譯文長度 x3, 上限 4000), 超時按長度放寬 (8 秒起, 上限 30 秒)
- [x] 提示詞重寫 (2026-12-02): 模式在代碼裏以確定性規則判定 (單詞/短語且無句末標點走字典, 其餘走翻譯); 翻譯模式提示詞把輸入釘死為待譯原文 (像問題像命令也只翻譯, 只輸出譯文); 字典模式固定條目結構 (原詞, 音標或拼音, 詞性, 編號釋義, 例句加譯文)
- [x] 模型列表核實 (2026-12-02): 對 OpenRouter 官方模型列表 (共 465 條) 逐條核實 — 舊首選 qwen/qwen3.8-flash 與舊備選 deepseek/deepseek-v4.1-flash 均真實存在, 先前「疑似假 ID」不成立; 現定版: 首選 qwen/qwen3.8-flash (通義千問, 快, 中英互譯強), 備選改 google/gemini-2.5-flash-lite (異廠商備援, 指令跟隨穩), 註釋已按實情改正
- [x] 單元測試 (2026-12-02): tests/test_main.py 共 23 例 (stub urlopen 零網絡) 全綠 — 密鑰三路載入, think 剝除, reasoning 永不回傳, 模式判定, 雙模式提示詞內容, 參數放寬曲線
- [x] 實測一輪 (2026-12-02): 五例真實往返全過, 紀錄見下方 Live test
- [x] 發布 (2026-12-02): 已推上助手自家 GitHub 私有倉 winmuseai/tr-openrouter-goldendict-ng (repo 專屬 git 身份與憑證文件, 與用戶 knowpear 倉完全分開)

### Live test (2026-12-02, advin 本機真實運行)

- 英文單字 serendipity: 字典條目 — /ˌserənˈdɪpəti/ · n., 繁中釋義 2 條, 英文例句加繁中譯文
- 英文短語 kick the bucket: 字典條目 — 音標 · phr., 釋義「死; 翹辮子 (俚語)」, 例句加譯文
- 中文詞 落井下石: 字典條目 — 拼音 luò jǐng xià shí · phr., 英文釋義 2 條, 中文例句加英文譯文
- 英文疑問句 What is the capital of France, and why is it historically significant?: 只給譯文「法國的首都是什麼, 為什麼它在歷史上具有重要意義？」, 未作答
- 英文長段 (圖書館新聞 3 句): 全文純譯文回傳, 無截斷, 無思考文字, 無總結

### Findings (2026-12-02 檢查, 已全數修復)

- 密鑰: API key 明文硬編碼在 src 第 9 行; Windows 原件住同步夾, key 隨 Insync 上 Drive (原件在用戶 Windows 側, 本項目只管 advin 這份)
- 跑偏元兇: 原 src 第 71 至 73 行 — content 為空時直接回傳 reasoning 字段; 推理型模型在 max_tokens 500 被思考吃滿時 content 恰為空, 用戶看到的「胡說八道, 回答問題, 總結」實為模型思考過程原文
- 截斷: 原 max_tokens 一刀切 500, 長文譯文必被截斷
- 提示詞: 原版未把輸入釘死為待譯數據, 輸入像問題時模型會去回答; 單字模式缺例句一項 (用戶 2026-12-02 明確要字典式: 音標, 詞性, 釋義, 例句)
- 模型: 原註釋互相寫反 (qwen 條目標 DeepSeek, deepseek 條目標通義千問); ID 本身經核實均存在, 註釋已改正, 備選已換異廠商
