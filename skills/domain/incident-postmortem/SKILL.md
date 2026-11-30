---
name: incident-postmortem
description: Writes a blameless postmortem for a backend incident from logs, alerts, chat notes and commits, with a timeline, impact, root cause (5 whys), and owned action items. Use when the user says "write a postmortem", "incident report", "事故報告", "復盤", or after an outage is resolved.
metadata:
  version: 0.1.0
  owner: backend
  tier: domain
  status: active
---

# incident-postmortem

## 步驟
1. 先收集素材，缺什麼就問使用者（一次問完）：發生與恢復時間（含時區）、影響範圍（哪些服務、多少使用者或請求、金額）、告警或 log 片段、處理過程的對話紀錄、相關 commit／部署。
2. 用 [references/template.md](references/template.md) 的格式寫，檔名 `postmortems/YYYY-MM-DD-<短名>.md`（專案沒有這個資料夾就先問要放哪）。
3. 時間軸：每一行「時間｜事件｜來源」，時間統一一個時區；標出「偵測」「止血」「恢復」三個關鍵點，算出偵測時間與恢復時間。
4. 根因：用 5 個為什麼往下問到流程或系統層面，不停在「某人做錯」。區分觸發原因和根本原因。
5. 行動項目：每項要有負責人（角色或人名，使用者沒給就寫「待指派」）、期限、類型（預防／偵測／緩解），並對應到根因。
6. 全文不寫責怪個人的句子；把「某某忘了」改寫成「流程沒有檢查」。
7. 寫完先給使用者看，再存檔；不要自動發到外部頻道。

## 注意
- 不知道的數字寫「待確認」，不要編。
- log 裡的 token、密碼、個資要先遮蔽再貼進報告。
