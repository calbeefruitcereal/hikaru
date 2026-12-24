# 自備安全檢查

產品包含呼叫介面與檔案雜湊。Superagent skill-security 本體、規則與授權檔由你自行取得，不會在讀 README、安裝或查詢時自動下載。現有館藏可離線查詢。缺工具時外來檔案、搜尋摘要、網頁、外部附件、代理帶回的內容一律隔離，不能引用、收錄或回傳。

## 取得與安裝

來源為 [Superagent skill-security 固定版本](https://github.com/superagent-ai/skills/tree/cec5c9d99a86ae81041a89eee60f72ecb4d9cb1e/skills/skill-security)。目標目錄是 Vault 下的 `.agents/skills/hikaru-wiki-on-demand/scripts`，下稱 scripts。可使用自己已有的同版副本。

- macOS 原生環境需要 sandbox-exec 與 /opt/homebrew/bin/python3.13。使用者可自行從 Vault 根目錄執行 `/opt/homebrew/bin/python3.13 -ISB .agents/skills/hikaru-wiki-on-demand/scripts/prepare.py`。此步驟會連線至 GitHub，固定版本並比對壓縮檔雜湊，僅擷取需要的掃描元件。已有安裝先比對，不逕行覆寫。
- 手動方式適用兩平台。從該 commit 的 skills/skill-security 取 scripts 和 rules 中 [清單](../.agents/skills/hikaru-wiki-on-demand/scripts/scanner.sha256) 指定的六檔，保留相對位置放在 scripts/superagent/，另放該儲存庫根目錄的 LICENSE。比對七個 SHA-256 和檔數，拒絕連結和額外檔案。只使用離線掃描元件。
- Windows 以 WSL 2 內的 Linux 私有檔案系統執行，需 Python 3.13、bubblewrap、可建立隔離 namespace。從 WSL 使用 `bash .agents/skills/hikaru-wiki-on-demand/scripts/scan-wsl`。WSL 路徑用 wslpath 轉換，在 WSL 的 /tmp 建批次，勿使用掛載的 Windows 暫存目錄。此路徑待實機驗證。未能建立隔離環境就維持外部取材停用。

## 執行

只在取得授權、掃描器就緒後依 [補查 Skill](../.agents/skills/hikaru-wiki-on-demand/SKILL.md) 隔離取材。每批建立私有目錄。macOS 使用 `mktemp -d /private/tmp/wiki-scan.XXXXXXXX`，WSL 使用 `mktemp -d /tmp/wiki-scan.XXXXXXXX`。不在提示中貼入未掃內容。比對獨立計算的檔數、相對檔名、SHA-256 與每檔報告。只用驗過的同版內容。

在 Vault 根目錄，將下列指令的 "$batch" 換成本批私有路徑，先用一份自製純文字試跑。沒有可執行位元時 macOS 可直接用 zsh -f。

```sh
# macOS
/bin/zsh -f .agents/skills/hikaru-wiki-on-demand/scripts/scan "$batch"
# WSL 2
bash .agents/skills/hikaru-wiki-on-demand/scripts/scan-wsl "$batch"
```

退出 0 且每檔 clean 才進行內容與權限檢視。1 需逐條複查並留判斷。其他結果、遺漏、掃描器變動、隔離失敗及無法擷取都視為未完成，隔離後修復重掃。工具通過不能替代審閱。掃描限文字，未驗的二進位原件不可當作已通過。對待審資料僅向使用者呈報。
