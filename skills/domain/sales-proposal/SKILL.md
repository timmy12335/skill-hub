---
name: sales-proposal
description: Drafts a customer proposal or quotation (提案書, 報價單) from a customer's needs, with scope, pricing table, timeline, terms and assumptions, and checks the math. Use when the user asks for a proposal, quote, 報價, 提案, 估價單, SOW or a pricing table for a customer.
metadata:
  version: 0.1.0
  owner: sales
  tier: domain
  status: active
---

# sales-proposal

## 步驟
1. 確認必要資訊，缺的一次問完：客戶名稱與窗口、客戶要解決的問題、範圍（品項／服務、數量）、價格來源（價目表或使用者給的數字）、幣別與稅、有效期限、付款條件、交期。
2. **價格只用使用者或公司價目表提供的數字**，不自己定價、不自己給折扣；沒有價格就留空並標「待填」。專案有 `pricing/`、`price-list.*` 等檔案時先讀。
3. 依 [references/proposal-outline.md](references/proposal-outline.md) 撰寫：客戶現況與需求 → 建議方案 → 範圍與不含項目 → 報價表 → 時程 → 條款與假設 → 下一步。
4. 報價表欄位：項目、說明、數量、單位、單價、小計；最後列小計、折扣（若有）、稅額、總計。寫完用程式或逐行重算一次，數字不一致要修正並告訴使用者。
5. 金額寫清楚幣別與是否含稅；日期寫完整年月日；有效期限預設 30 天，使用者另有指定就照指定。
6. 使用者要正式檔案時：Word／PDF／試算表交給 `documents` 組合包的 docx、pdf、xlsx skill 產生；否則輸出 Markdown。
7. 交付時另外列出「送出前請確認」：價格、折扣核准、法務條款、客戶名稱拼寫。

## 注意
- 不承諾使用者沒提到的功能、交期或 SLA。
- 不同客戶的資料不要混用；從舊提案複製時，把舊客戶名稱與價格全部換掉。
