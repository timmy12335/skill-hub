---
name: api-breaking-change
description: Checks a backend diff for breaking API changes (removed or renamed endpoints and fields, changed types, new required params, changed status codes, DB columns clients depend on) and proposes a safe rollout. Use before merging or when the user asks "will this break clients", "is this backward compatible", or reviews an API, OpenAPI, protobuf or GraphQL change.
metadata:
  version: 0.1.0
  owner: backend
  tier: domain
  status: active
---

# api-breaking-change

## 步驟
1. 找出這次的變更範圍：有指定 PR 或分支就 `git diff <base>...HEAD`，否則 `git diff --staged`，再沒有就 `git diff`。
2. 只看「對外契約」：路由／controller、OpenAPI／Swagger、`.proto`、GraphQL schema、DTO／序列化類別、公開 SDK、事件／訊息格式、資料庫遷移（欄位被其他服務讀取時）。
3. 逐項標記，分三級：
   - **破壞**：刪除或改名 endpoint／欄位／enum 值；欄位型別或格式改變；選填變必填；新增必填參數；改變預設值、單位、時區、分頁方式；改變錯誤碼或 HTTP status；刪除 DB 欄位或改名。
   - **需注意**：新增 enum 值（舊客戶端可能 switch 不到）、回應變慢或變大、權限更嚴格、rate limit 改變。
   - **相容**：新增選填欄位、新增 endpoint、只改內部實作。
4. 對每個「破壞」項目，給出相容做法：保留舊欄位並標 deprecated、加新版本路徑（`/v2`）或 header 版本、先擴充後收縮（expand → migrate → contract）、feature flag、雙寫。
5. 輸出一張表：`項目｜級別｜影響的呼叫端｜建議做法`，最後列出上線順序（先部署哪個服務、何時可移除舊欄位）。
6. 若專案有 `CHANGELOG.md` 或 API 文件，提醒要補哪一段；不要自己改 API 程式碼，除非使用者要求。

## 注意
- 看不到呼叫端時，明說「假設有外部呼叫端」，不要猜沒人用。
- 資料庫遷移的「刪欄位」一律分兩次部署：先停止讀寫，下一版再刪。
