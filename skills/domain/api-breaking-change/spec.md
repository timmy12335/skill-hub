# api-breaking-change — Spec

- 層級：domain
- 負責人：backend
- 建立日期：2026-11-30
- 目標模型：任一 Claude 模型

## 目標
後端改 API 時最常出事的是「沒發現這是破壞性變更」。讓 agent 在合併前用固定清單檢查，並給出相容的上線方式。

## 觸發時機
- 「這樣改會不會壞掉舊的 client？」
- 「幫我看這個 PR 有沒有 breaking change」
- 「這次 API 改動向下相容嗎」
- 「我要把 user_name 改成 username」
- 不該觸發：「幫我寫一個新的 endpoint」（只是新增）、「幫我寫 commit message」

## 產出
分級表（破壞／需注意／相容）＋每個破壞項目的相容做法＋上線順序。

## 工具
- 必用：git diff
- 禁用：未經同意修改 API 程式碼、push

## 成功標準
刪除／改名欄位一定被列為「破壞」；給出 expand → migrate → contract 或版本化的做法；新增選填欄位不誤報為破壞。

## 退場條件
若專案已用 oasdiff／buf breaking 等工具在 CI 擋下，且 ablation 顯示沒差，改為 deprecated。
