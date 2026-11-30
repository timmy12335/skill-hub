---
name: meeting-notes
description: Turns a meeting transcript, recording summary or rough notes into structured minutes with decisions, action items (owner and due date), open questions and a short recap message ready to send. Use when the user pastes meeting notes or a transcript, or asks for 會議紀錄, minutes, 會後整理, action items or a recap.
metadata:
  version: 0.1.0
  owner: pm
  tier: domain
  status: active
---

# meeting-notes

## 步驟
1. 讀完全部內容再動手。認出會議類型（內部討論、客戶會議、週會、需求訪談），客戶會議要多抓「客戶的需求、顧慮、預算、時程、決策者」。
2. 依下列格式輸出：
   ```
   # <會議名稱>｜YYYY-MM-DD
   與會：…
   ## 摘要（3 句內）
   ## 決議
   - …
   ## 待辦
   | 事項 | 負責人 | 期限 |
   ## 待確認
   - …（要問誰）
   ## 會後訊息（可直接貼）
   ```
3. 決議只放「已經同意」的事；還在討論的放「待確認」。
4. 待辦每項都要有負責人和期限；逐字稿沒說的寫「待指派」「待定」，不要猜。
5. 「會後訊息」是給與會者的短訊（5–8 行），語氣依會議類型調整；客戶會議用正式語氣，並只放可以給客戶看的內容。
6. 使用者要存檔時，檔名 `meetings/YYYY-MM-DD-<主題>.md`；客戶會議若專案有 `customer-followup` skill，提醒可以接著產生跟進信。

## 注意
- 逐字稿裡的閒聊、重複內容直接省略。
- 不要把內部討論（報價底線、對客戶的評價）放進會後訊息。
