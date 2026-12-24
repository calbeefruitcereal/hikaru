---
name: hikaru-wiki
description: "使用者要求問 Wiki、查館藏、跨專案取證、接續補查、確認回傳或委託歸檔時，在呼叫方使用。透過 Orca 找到已設定的私人 Wiki，核對回覆與出處。"
---

# 從其他專案問 Wiki

讀本 Skill 旁的 target.md 取得部署者選定的 Vault 絕對路徑、Orca 工作區識別、允許的回傳方式與本機案件紀錄位置。沒有設定、路徑不符或有多個同名工作區時停下核對，不按名字猜測。呼叫方只把最小問題交給 Wiki，不直接查其他工作區檔案。在 Wiki 本身操作請直接走 AGENTS.md。

## 查庫與追問

1. 依本機 orca-cli 指引選執行檔，讀相符版本的 `orca skills get orca-cli`。以下 orca 代表該執行檔。用 `orca worktree show --worktree "path:<Vault絕對路徑>" --json` 核對已綁定的工作區識別、主機與路徑。資料夾未列在 worktree list 時用 worktree ps。核對使用者允許傳送的範圍。只用同一已選主機。
2. 用 agent list 和 agent show 辨認自己的 Orca Chat，核對呼叫方專案、工作區與本次原始問句，回覆地址為 orca_session_id 加冒號與 Chat ID。若分頁無法唯一識別，只在取得授權後做可直接讀回的普通查詢，不猜異步回傳地址。終端代理用 orchestration 郵件及已核對的 terminal handle。
3. 新問題用 `orca agent launch --worktree "path:<Vault絕對路徑>" --agent codex --surface chat --json` 開新 Chat，依已設定的可用模型及強度追加參數。核對 result.worktreeId、result.outcome.kind 為 structured 及 sessionId，再用 agent show 複查。首訊前 places 空時核對 launch 回執、送後再查。追問沿用同一代號和分頁。
4. 先在使用者允許的本機案件紀錄留題號、唯一代號、用途、限制、收件地址與 Wiki Chat，勿寫入對方的專案。用 `orca agent send <WikiChatID> "<訊息>" --json`，以安全引數傳送，記 requestId。訊息含代號、問題、用途、時點、證據缺口、明確授權界線和已核對的回覆地址。一般查詢要求 Wiki 在該 Chat 直接回答，由此處讀回，不再另發一份。禁止把原始對話、私人設定交給搜尋引擎。
5. 以 `orca agent wait <requestId> --timeout 60 --json` 查回合，再 `orca agent read <WikiChatID> --json` 按代號核對回答。逾時接續等，接受訊息不等於已回答。回覆給使用者時保留結論、Vault 相對路徑、段落或原句、可用網址、日期、審閱狀態、反例及未知。無結果如實說明。

## 補查與換頁

Wiki 判斷是否缺證。受理後記協調分頁、案件版本與狀態。本人審完前只收進度，不向其他分頁索取待審內容。交接時從指定案件紀錄讀原代號、原問題、已收版本和原始請求，向原協調分頁報新地址與接手依據。協調者已關才開新 Wiki Chat，僅要求接續原案。不得僅憑代號取走結果。送達不明先核對原請求與已收版本，不重派。

審後核對來源與本人裁定範圍，在授權內將版本、採用位置或未採用理由記入本機案件紀錄。沿原代號向協調者確認版本與落地位置。已落地只補確認。確認不明保留待確認，收到 Wiki 確認才結案。

## 歸檔

僅受明示委託才傳送指定版本與必要附件，附原題號、來源、取代關係、回覆地址與限制。核對回執、檔案位置、版本與缺項，保留原檔。查詢不自動觸發歸檔或刪除。
