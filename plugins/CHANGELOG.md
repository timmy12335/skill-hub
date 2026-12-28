# 外部 plugin／工具版本紀錄

## 2026-12-28
- `plugin:superpowers@superpowers-marketplace` 7.0.2 → 7.1.0：上游新版（每週自動檢查）
- `tool:graphify` 0.9.123 → 0.9.137：上游新版（每週自動檢查）
- `plugin:impeccable@impeccable` 4.12.0 → 4.13.21：上游新版（每週自動檢查）
- `tool:context7` 0.13.1 → 0.13.9：上游新版（每週自動檢查）
- `plugin:ponytail@ponytail` 5.3.3 → 5.4.0：上游新版（每週自動檢查）
- `plugin:postman@claude-plugins-official` 2.6.0 → 2.7.2：上游新版（每週自動檢查）
- `plugin:pstack@cursor-plugins` 0.15.49 → 0.15.51：上游新版（每週自動檢查）
- `plugin:understand-anything@understand-anything` 2.9.8 → 2.10.8：上游新版（每週自動檢查）

## 2026-11-30
- 新增三個選用組合包（domain，不在 starter），2026-11-30 用 SkillSpector 靜態掃描：
  - `plugin:ponytail@ponytail` 5.3.3，組合包 `ponytail`：0/100 SAFE
  - `tool:caveman` 5.1.0，組合包 `caveman`：只裝 skill（caveman、ultracave、megacave），不裝 CLI／proxy；`skills/caveman` 0/100 SAFE（整個 repo 100/100，見組合包 warning）
  - `tool:idea-hunt` 2.0.0（固定 commit bbfa2a79），組合包 `idea-hunt`：24/100 CAUTION，2 個誤判，低於門檻
- ponytail 和 caveman 同屬 `output-style` 類，同時開 `tools`／`doctor` 會警告
- `plugin:superpowers@superpowers-marketplace` 7.0.0 → 7.0.2：使用者要求一起升級
- `plugin:cloudflare@cloudflare` 1.0.0 → 1.0.4：使用者要求一起升級
- `plugin:impeccable@impeccable` 4.1.1 → 4.12.0：使用者要求一起升級
- `tool:context7` 0.13.0 → 0.13.1：使用者要求一起升級
- `plugin:postman@claude-plugins-official` 2.0.1 → 2.6.0：使用者要求一起升級
- `plugin:ui-ux-pro-max@ui-ux-pro-max-skill` 2.13.0 → 2.15.0：使用者要求一起升級
- `plugin:understand-anything@understand-anything` 2.9.4 → 2.9.8：使用者要求一起升級

## 2026-11-29
- 開始記錄外部 plugin／工具的版本：每筆加 `version`（目前採用、審核過的版本）與 `upstream`（去哪裡查新版）。之後用 `skillctl versions --bump` 更新，會自動寫進這裡。
- 依 2026-11-24 盤點清單新增（`version` = 盤點時本機實際安裝的版本；括號內是 2026-11-29 查到的上游版本，尚未採用）：
  - `plugin:impeccable@impeccable` 4.1.1（上游 4.12.0），組合包 `impeccable`，domain
  - `plugin:ui-ux-pro-max@ui-ux-pro-max-skill` 2.13.0（上游 2.15.0），組合包 `ui-ux-pro-max`，domain
  - `plugin:understand-anything@understand-anything` 2.9.4（上游 2.9.8），組合包 `understand-anything`，domain
  - `plugin:cloudflare@cloudflare` 1.0.0（上游 1.0.4），組合包 `cloudflare`，domain
  - `plugin:postman@claude-plugins-official` 2.0.1（上游 2.6.0），組合包 `postman`，domain
  - `plugin:playwright@claude-plugins-official` 無版本號（官方 marketplace 沒提供），組合包 `playwright`，core
  - `plugin:document-skills@anthropic-agent-skills` 1.0.0，組合包 `documents`，domain
  - ECC（Everything Claude Code）改成只裝精選 skill：`tool:ecc-core`（core）、`tool:ecc-frontend`、`tool:ecc-infra`、`tool:ecc-python`、`tool:ecc-content`（domain），固定 2.2.3。盤點時本機是 1.10.0 full profile（185 個 skill），因為是重新以選擇性安裝導入，直接採用目前上游版本。
- 既有項目補上版本：
  - `plugin:superpowers@superpowers-marketplace` 7.0.0（盤點時安裝的版本；上游 7.0.2）
  - `tool:context7` 0.13.0（原本安裝指令就固定這版；上游 0.13.1）
  - `tool:graphify` 0.9.123、`tool:gitnexus` 1.6.12、`plugin:pstack@cursor-plugins` 0.15.49：盤點沒有記錄版本，以 2026-11-29 的上游版本為基準。graphify 與 GitNexus 的安裝指令改成裝這個固定版本。
  - `tool:archify` 不追蹤：用 skills CLI 從 GitHub 最新版安裝，上游沒有版本號。
