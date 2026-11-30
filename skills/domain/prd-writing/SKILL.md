---
name: prd-writing
description: Turns a feature idea, customer request or meeting notes into a PRD with problem, goals and non-goals, user stories, acceptance criteria, success metrics, risks and open questions. Use when the user asks for a PRD, spec, 需求文件, 規格, user stories or acceptance criteria.
metadata:
  version: 0.1.0
  owner: pm
  tier: domain
  status: active
---

# prd-writing

## 步驟
1. 先確認四件事，缺的一次問完（最多 4 題）：要解決誰的什麼問題、為什麼現在做、怎樣算成功（可量測）、有沒有不做的範圍或期限。使用者說「先寫草稿」就把不知道的標成「待確認」繼續。
2. 用 [references/prd-template.md](references/prd-template.md) 的章節寫。專案若已有 `docs/prd/` 或其他 PRD，沿用它的格式與命名。
3. 使用者故事寫成「身為〈角色〉，我想要〈能力〉，以便〈價值〉」，每個故事附 2–5 條驗收條件，用 Given / When / Then。
4. 成功指標要有基準值、目標值、量測方式；說不出來就列進「待確認」。
5. 「不做的事」至少寫 2 條，避免範圍膨脹。
6. 風險分產品、技術、法務／資安三類；開放問題寫明要問誰。
7. 交付前自查：每條驗收條件都能被測試；沒有寫實作細節（那是工程設計文件的事）。

## 注意
- 篇幅以 1–3 頁為準；細節放附錄。
- 需要畫流程圖時，若專案有 `docs-visual`（archify）就交給它。
