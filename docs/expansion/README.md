# 擴充到全日本航線：調查資料（2026-11-30）

目的：決定哪些航線值得納入知識庫、資料是否可信、授權是否允許、要花多少工時。**這裡的內容都不是知識庫文件**，不可直接上傳 Dify。

| 目錄 | 內容 | 驗證者 |
|---|---|---|
| `raw/` | 第一份 agent 的原始調查報告（未經核對，保留原樣；有已知錯誤，例如下關–釜山票價是被註解的舊資料） | agent，**未驗證** |
| `routes/international/` | 國際航線（博多–釜山、下關–釜山、石垣–基隆）逐檔驗證，加上無法確認的項目 | Claude 本人逐頁開啟 |
| `routes/domestic/` | 國內長程 12 家營運者逐檔驗證，附 `batch1-summary.md`、`batch2-summary.md` | agent 逐頁開啟；**抽查中** |

每個檔案的驗證標記：**[已開]** 親自打開並看到內容、**[未驗證]** 沒看到或沒讀。PDF 的內容一律未讀（環境沒有 PDF 抽字工具）。
結論與下一步見對話記錄；決定範圍後再整理為 `docs/expansion-plan.md`。

## 博多–釜山（第 1 階段）
- 清洗紀錄：[`routes/international/camellia-data-cleaning.md`](routes/international/camellia-data-cleaning.md)
- **上線檢查清單**（條件、提交分組、PROD 手動步驟、回滾、已知問題、決策紀錄）：[`west-japan-phase1-release-checklist.md`](west-japan-phase1-release-checklist.md)
