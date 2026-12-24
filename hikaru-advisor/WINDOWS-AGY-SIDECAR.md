# Windows 實作實例：Orca Antigravity 灰字側車（提示詞替換＋87% 快取命中）

本文件記錄在 **Windows + Orca（v1.4.322）+ Antigravity (`agy` 1.6.4)** 環境下，透過本機 stdio proxy（`agy-advisor-proxy` + `agy-advisor-proxy.cmd`）同時達成三個目標的實作與實機驗證結果：

1. **命中 Prompt Cache（第 2 輪起 86.9%～88.5%）**
2. **在 Orca 原生輸入框顯示可按 `Tab` 帶入的灰字建議**
3. **可自由替換建議提示詞（沿用同目錄 `prompt.txt`，改檔自動輪換生效）**

---

## 1. 背景：為什麼 Antigravity 跟 Codex 做法不同？

| 項目 | Codex（`codex-advisor`） | Antigravity（`agy-advisor-proxy`） |
|---|---|---|
| Orca 建議取樣機制 | 原生 `thread/sample`，直接沿用主對話 `threadId` | 無原生抽樣 RPC，Orca 在背景另開獨立 warm sidecar（`acp-warm-sidecar-worker.ts`） |
| 預設快取表現 | 沿用主對話快取 | Orca 每輪都 `session/new` → `session/prompt` → `session/close`，**實測 3 輪全為 0% 快取命中**（每輪重吞 ~15.8k 未快取輸入） |
| 預設思考開銷 | 明確帶 `effort: "low"` | 未設定 `thought_level: "low"`，單輪思考 token 可達 1,300～2,300，延遲 7～12 秒 |
| 修改 Command 後生效時機 | 重開新 Chat 即生效 | 需等既有背景側車閒置回收（預設 5 分鐘）或結束舊側車行程 |

---

## 2. 核心架構：透明 `sessionId` 池化與虛擬 ID 映射

`agy-advisor-proxy` 透過 Orca 的 **設定 → 代理程式 → Antigravity → 命令（Command）** 掛載，底層仍執行真正的 `agy.exe`，並精準分流：

### 2.1 只攔截側車，主對話完全直通
- 偵測啟動參數含 `--include-default-customizations=false` 或 `acp-text-task-homes`（Orca `acp-warm-sidecar-worker.ts` 專屬參數）時，進入側車 proxy 模式。
- 一般主對話與 CLI 指令（如 `--version`）直接 `subprocess.call` 原樣交給 `agy.exe`，零干預、不影響主對話。

### 2.2 解決「每輪重開 session 導致 0% 快取」
Orca `acp-warm-sidecar-turn.ts` 每輪會依序送出 `session/new` → `session/set_model` → `session/prompt` → `session/close`，且對收到的 `session/update` 嚴格檢查 `params.sessionId === sessionId`。

Proxy 在中間做一層透明映射：
1. **第 1 輪（暖機）**：
   - 轉發 `session/new` 取得底層 `real_sid`，並在 `session/new` 與 `session/set_model` 回應前，由 proxy 主動補送內部 RPC `session/set_config_option(thought_level=low)`（回應由 proxy 吞掉，不干擾 Orca）。
   - 將提示詞替換為同目錄 `prompt.txt`（保留 `<conversation_state>...</conversation_state>`）。
   - 收到 Orca 的 `session/close` 時，**不轉發給 `agy.exe`**，直接合成 `{}` 回傳給 Orca，將 `real_sid` 留在池中待命。
2. **第 2～N 輪（命中快取）**：
   - 收到 `session/new` 時，0 毫秒合成新的虛擬 ID（`<real_sid>-v1`、`-v2`…）回傳給 Orca（附帶已設定好的 `currentModelId`，連 `set_model` 一併省下）。
   - 收到 `session/prompt` 時，將 `sessionId` 改寫回 `real_sid`，並只送精簡的新 `<conversation_state>`（規則已留在前綴快取內）。
   - 收到 `agy.exe` 回傳的 `session/update`（`agent_message_chunk`）時，把 `params.sessionId` **改寫回該輪的虛擬 `v_sid`**，讓 Orca 嚴格比對通過、正常顯示灰字。
3. **安全輪換與異常保護**：
   - 預設每 15 輪（`ADVISOR_MAX_REUSE`）自動關閉舊 `real_sid` 並開新 session，避免上下文無限膨脹。
   - **Hot Reload（熱重載）**：每次 `session/new` 比對 `prompt.txt` 與 `prompt-override.txt` 的內容 SHA-256，只要檔案新增、修改（即使字數不變）或刪除，立刻自動關閉舊 `real_sid` 並以新提示詞開新 session，無須重啟 Orca 或側車。
   - 若遇 `session/cancel`／錯誤／`rate_limit`，立刻關閉舊 session 輪換。
   - 預設**不寫任何 log 到磁碟**（不保存建議與對話），僅在手動設定 `ADVISOR_LOG=<路徑>` 時輸出 JSONL 診斷紀錄。

---

## 3. 實測數據

### 3.1 對照實測：Orca 原生做法 vs 同行程重用 `sessionId`
以與 Orca 側車相同的啟動參數（`agy acp --include-default-customizations=false --disable-telemetry`）連跑 3 輪：

| 方案 | 輪次 | 延遲 | 未快取輸入 | 快取命中 | 命中率 | 思考 Token |
|---|---|---:|---:|---:|---:|---:|
| Orca 原生（每輪 new + close） | Turn 1 | 12.69s | 15,354 | 0 | **0%** | 2,352 |
| | Turn 2 | 2.79s | 15,872 | 0 | **0%** | 211 |
| | Turn 3 | 7.11s | 15,883 | 0 | **0%** | 1,327 |
| 重用單一 `sessionId` + `thought_level=low` | Turn 1（暖機） | 2.73s | 15,889 | 0 | 0% | 189 |
| | Turn 2 | **1.99s** | **2,773** | **13,472** | **82.9%** | **73** |
| | Turn 3 | **1.88s** | **2,274** | **14,196** | **86.2%** | **96** |

> 註：`agy` 回傳的 `inputTokens` 為未快取輸入，命中率以 `cachedReadTokens / (inputTokens + cachedReadTokens)` 計算。

### 3.2 Orca 實機端對端驗收（Windows 11 + Orca v1.4.322 + `agy` 1.6.4）
將 Orca 的 Antigravity「命令」設為 `agy-advisor-proxy.cmd` 後，於真實 Orca 對話連續觸發 4 輪灰字建議：

| 輪次 | 模式 | 延遲 | 未快取輸入 | 快取命中 | 命中率 | 思考 Token | Orca 輸入框實際灰字 |
|---|---|---:|---:|---:|---:|---:|---|
| Turn 1 | `prompt_init`（`prompt.txt`） | 3.91s | 14,644 | 0 | 0% | 602 | 幫我看快取命中率 |
| Turn 2 | `prompt_reuse` | 2.44s | 2,215 | 14,645 | **86.9%** | 166 | 幫我查第2輪的快取命中率 |
| Turn 3 | `prompt_reuse` | 4.99s | 2,193 | 16,861 | **88.5%** | 214 | `NO_PREDICTION` |
| Turn 4 | `override`（單行抽換驗證） | 2.13s | 2,378 | 17,005 | **87.7%** | 61 | 今天晚餐吃熱騰騰的牛肉麵吧 |

> **灰字過濾器注意事項**：Orca 的 `readPromptSuggestionText` 會過濾過長或多段 Markdown 條列輸出。做煙霧測試抽換時，提示詞應要求模型只輸出單行簡短句子，才會顯示於輸入框。

---

## 4. Windows 安裝與驗收步驟

### 4.1 確認環境
確認 `hikaru-advisor/` 目錄內有 `agy-advisor-proxy.cmd`、`agy-advisor-proxy`、`prompt.txt`，並在 PowerShell 驗證：

```powershell
py -3 --version
agy --version
.\agy-advisor-proxy.cmd --version
```

`agy-advisor-proxy.cmd --version` 應回傳與 `agy --version` 相同的版本號且結束碼為 `0`。

### 4.2 設定 Orca
1. 開啟 Orca **設定 → 聊天與語音 → 建議的提示詞**：
   - 開啟「為其他代理程式建議下一個提示詞」
   - 產生建議的代理程式選擇 **Antigravity**
2. 開啟 Orca **設定 → 代理程式 → Antigravity → 命令（Command）**：
   - 填入 `agy-advisor-proxy.cmd` 的完整絕對路徑（例如 `C:\path\to\hikaru-advisor\agy-advisor-proxy.cmd`），按 Enter 或點擊輸入框外確認存檔。
3. 若原本背景已有舊的側車行程（命令列含 `acp-text-task-homes`），等它閒置 5 分鐘自動回收，或結束該側車行程（勿動主對話行程），下一輪回覆後 Orca 即會透過 `agy-advisor-proxy.cmd` 啟動新側車。

### 4.3 調整提示詞與還原
- **改提示詞（支援 Hot Reload）**：直接以 UTF-8 編輯同目錄 `prompt.txt` 並存檔。Proxy 以內容 SHA-256 即時偵測變動（含同字數修改、新增或刪除），下一輪建議自動輪換 session 套用新提示詞，無須重啟 Orca 或側車。
- **還原**：將 Orca 設定中的 Antigravity「命令」清空或改回 `agy` 即可。

---

## 5. 可選環境變數

| 環境變數 | 預設值 | 說明 |
|---|---|---|
| `ADVISOR_AGY` | `agy` | 指定真正的 `agy.exe` 絕對路徑（具自指防護，不可指向 proxy 本身） |
| `ADVISOR_PYTHON` | 自動偵測 `py -3` / `python` | 指定 `python.exe` 絕對路徑，避開 WindowsApps stub |
| `ADVISOR_MODEL` | `follow` | `follow` 自動旁聽主對話選用的模型（透過暫存檔同步，不碰 Orca DB）並轉成同家族 `-low` 版本（例如 `neon-medium` → `neon-low`、`hydrogen-medium` → `hydrogen-low`、`helium-medium` → `helium-low`）；亦可填具體 `modelId` 鎖定，或設 `auto` 退回 Orca 預設 |
| `ADVISOR_MAX_CHARS` | `215` | 串流輸出安全截斷字數上限（低於 Orca 220 字硬門檻，避免整則被丟棄；設 `0` 關閉） |
| `ADVISOR_MAX_WORDS` | `26` | 串流輸出空白詞數上限（低於 Orca 28 詞硬門檻；設 `0` 關閉） |
| `ADVISOR_POOL` | `1` | 設為 `0` 可關閉 `sessionId` 重用（用於對照快取） |
| `ADVISOR_SWAP` | `1` | 設為 `0` 可關閉 `prompt.txt` 替換（保留 Orca 原生提示詞） |
| `ADVISOR_MAX_REUSE` | `15` | 單一底層 `real_sid` 最大重用輪數，達上限自動輪換 |
| `ADVISOR_LOG` | *(未設定，不寫檔)* | 設為檔案路徑時輸出 JSONL 診斷紀錄（含每輪 token 與快取命中率） |
| `ADVISOR_PROMPT_FILE` | 同目錄 `prompt.txt` | 指定自訂提示詞檔案路徑 |
| `ADVISOR_OVERRIDE_FILE` | 同目錄 `prompt-override.txt` | 檔案存在時強制整段抽換提示詞（煙霧測試用，刪檔即還原） |
