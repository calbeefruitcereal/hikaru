# Advisor 0.1.0-rc · Orca 的 Codex 建議回覆

讓 Orca 在助理回覆後，試著提出一則能省下一步、指出遺漏或釐清取捨的建議。有用就按 Tab 帶入草稿，編輯後自行送出。沒有值得補充的事可以留白。

**本機候選版，支援 macOS 與 Windows。** macOS 已在隔離的 Orca 1.4.320 用模擬回覆測過提示詞抽換和 Tab 帶入。Windows 版透過 `codex-advisor.cmd` 啟動，已在本機測過版本轉送與 stdio 提示詞抽換模擬；尚未在 Windows 實機 Orca 介面完成端對端驗收。真實建議品質依模型和情境而異。無須安裝 Skill。

## 開始使用

將整包解壓到自己的固定目錄。在 Orca 新 Chat 拖入這份 README，說「讀這份」。想安裝時再告訴代理「幫我安裝 Advisor」。只讀文件不代表同意更改設定。

### 給協助安裝的代理

1. 從 README 所在目錄核對同包的 `codex-advisor`、`advisor.py`、`prompt.txt`。只有文字或缺檔時請使用者提供完整的 0.1.0-rc 包。保留既有提示詞與設定，更新時用獨立目錄，先比較差異。
2. 確認 macOS、Python 3、已可用的 Codex CLI 與 Orca 原生 Codex Chat。先記下 Settings → Agents → Codex → Command 原值。若原本有自訂啟動器，先核對相容性，避免覆蓋它。說明影響所有透過新命令開啟的專案。沿用 Orca 的建議取樣與既有服務，可能使用模型額度。工具不另發請求、不保存建議或對話。
3. 取得安裝授權後，從解壓目錄執行下列指令。確認 Python 和 Codex 路徑在 Orca 的環境也能找到。若找不到，請先解決環境差異再切換。可透過 Orca 繼承的 `ADVISOR_CODEX` 指定真正的 Codex 執行檔絕對路徑，不能指向啟動器本身。

```sh
command -v python3
command -v codex
chmod 700 ./codex-advisor
./codex-advisor --version
```

4. 確認版本與 `codex --version` 一致。把 Command 設為此目錄下 `codex-advisor` 的絕對路徑，開啟 Suggested prompts。若需使用者操作，提供確切路徑。重開 Codex Chat。這會讓啟動器在本機轉送 Codex 通訊，只對符合條件的灰字取樣換提示詞。
5. 在允許使用模型的情況下，開新 Chat 說「我要讓兩家店各自上傳照片，我只在自己的管理員帳號測過。請用一句話整理現況。」回覆完成後留空輸入框，觀察建議是否點出權限或隔離問題。按 Tab 應只帶入草稿。模型可能留白，沒有灰字時無法單憑畫面判斷是否抽換成功。回報已測範圍與未驗項目。

### Windows 啟動方式

1. 確認同目錄有 `codex-advisor.cmd`、`codex-advisor`、`advisor.py`、`prompt.txt`。
2. 在 PowerShell 確認 Python 與 Codex 可用（可用環境變數 `ADVISOR_PYTHON` 指定 `python.exe` 絕對路徑，避免撞到 `WindowsApps` 入口；用 `ADVISOR_CODEX` 指定真正的 `codex.exe` 絕對路徑）：

```powershell
py -3 --version
codex --version
.\codex-advisor.cmd --version
```

3. 把 Orca 的 Settings → Agents → Codex → Command 設為此目錄下 `codex-advisor.cmd` 的絕對路徑，開啟 Suggested prompts，重開 Codex Chat。停用時恢復原 Command 即可。

### Antigravity（`agy`）Windows 側車實作

若在 Windows 上使用 Orca 內建的 Antigravity 灰字建議側車，可透過同目錄的 `agy-advisor-proxy.cmd` 達成提示詞替換與 ~87% Prompt Cache 命中，詳見 [WINDOWS-AGY-SIDECAR.md](./WINDOWS-AGY-SIDECAR.md)。

## 換提示詞與還原

先備份 `prompt.txt`，再以 UTF-8 純文字改寫。下次符合條件的取樣會重讀它。保留只擬稿、不使用工具與無建議時輸出 `NO_PREDICTION` 的要求。檔案缺失、空白或讀取失敗時沿用原取樣。要停用時恢復原 Command 並重新啟動 Codex Chat。

本版對應 Orca 1.4.320 的原生提示詞與 Codex stdio app-server。原文或取樣標記變更時會原樣轉送。灰字請求指定 `gpt-6.3-astra`、`low`，實際設定由服務決定，模型不可用可能沒有建議。建議最多保留 1,000 個 UTF-16 單位，可能在句中截斷。主對話不改。
