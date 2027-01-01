# Skill Hub — 通用 Agent Skill 管理框架

把所有專案共用的 agent skill 放在這一個 repo 管理，同一份可給 Claude Code、Codex、Cursor 使用，任何專案只要 `init` 一次，
之後 `sync` 就會依設定自動安裝、更新、移除 skill。做法參考
[Uber 的 agent skill 管理方式](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/)，縮小成個人／小團隊可用的版本。
只需要 Python 3.9+，沒有其他相依套件。

完整中文教學見 [docs/guide.html](docs/guide.html)（clone 後直接用瀏覽器開）。第一次用請先看[給新成員：怎麼開始用](#給新成員怎麼開始用)。

## 結構

```
skill-hub/
├── skills/
│   ├── always-on/      每個專案預設安裝（description 要短）
│   ├── core/           常用、有負責人、修改需平台審查
│   └── domain/         任何人可發佈，1 人 review + CI
│       └── <name>/
│           ├── spec.md          意圖（給人看）
│           ├── SKILL.md         指令（給 agent 看，≤500 行）
│           ├── references/      需要時才讀的細節
│           ├── scripts/         需要時才執行的腳本
│           ├── evals/cases.jsonl
│           └── CHANGELOG.md
├── plugins/*.json      skill 組合包（外部 plugin／工具帶 version 與 upstream）
├── plugins/CHANGELOG.md  外部 plugin／工具的版本變更紀錄
├── plugins/available-versions.json  上游可選版本（看板的版本選單用）
├── teams/*.json        各團隊的必裝與建議
├── telemetry/*.json    成員送進來的匿名使用彙總（看板用）
├── security/scan-results.json  安全掃描結果與已接受的風險
├── templates/skill/    新 skill 範本
├── hooks/skillhub_usage.py   使用量紀錄 hook
├── tools/skillctl.py   CLI
├── tools/dashboard.html  看板範本（skillctl ui／dashboard 用）
├── docs/guide.html     中文教學（docs/screenshots/ 是看板截圖）
└── skillhub.json       hub 預設設定（第 1 層）
```

## 快速開始

```bash
# 1. 把 hub 放在固定位置，並設 alias
git clone <your-repo> ~/skill-hub
alias skillctl="python3 ~/skill-hub/tools/skillctl.py"

# 2. 在任一專案啟用
cd ~/projects/my-app
skillctl init --plugins starter     # 建 .skillhub.json、註冊 hook、安裝 skill
# 也用 Codex / Cursor：skillctl init --plugins starter --agents claude codex cursor

# 3. 之後 hub 有更新時
skillctl sync
```

## 給新成員：怎麼開始用

### A. 加入已經有的 hub（一般成員）

需要 Python 3.9+、git，以及你用的 agent（Claude Code、Codex 或 Cursor）。要回報使用量或送自建 skill 時再裝 [GitHub CLI](https://cli.github.com/) 並 `gh auth login`。不用裝任何 Python 套件。

```bash
# 1. clone hub、設 alias（bash 用 ~/.bashrc；Windows 直接用 py %USERPROFILE%\skill-hub\tools\skillctl.py）
git clone https://github.com/<組織或帳號>/skill-hub.git ~/skill-hub
echo 'alias skillctl="python3 ~/skill-hub/tools/skillctl.py"' >> ~/.zshrc && source ~/.zshrc
skillctl teams                      # 看有哪些團隊、各自必裝什麼

# 2. 在專案裡選團隊啟用
cd ~/projects/my-api
skillctl init --team backend        # 其他：frontend、pm、sales
skillctl tools                      # 團隊要的外部工具（Context7、ECC…）與安裝指令
skillctl doctor                     # 檢查 skill、hook、必裝 plugin

# 3. 平常
cd ~/skill-hub && git pull && cd - && skillctl sync   # hub 有更新時
skillctl ui                         # 在本機開看板
skillctl papercut meeting-notes "待辦沒抓到負責人"    # skill 有小問題就回報
skillctl report --pr                # 每週一次，把匿名使用量送回 hub
```

- PM 和業務的「專案」不一定是程式 repo：任何放提案、會議紀錄、需求文件的資料夾都能 `init`，在那裡開 Claude Code 就會用到團隊的 skill。
- 第一次在專案開 Claude Code 時，同意安裝 superpowers 和團隊要的 plugin。
- 平常直接跟 agent 說要做什麼（「幫我把這段會議整理成紀錄」），agent 會自己挑 skill；不確定時問「有沒有 skill 可以…」，`find-skills` 會到 hub 找。

### B. 替自己的組織建一份 hub

1. Fork 這個 repo（或下載 zip 推到新 repo），公司內部用建議設成私有。
2. 改 `.github/CODEOWNERS` 和 `teams/*.json` 的 `owners`；刪掉 `telemetry/` 裡的 json（保留 README）；`security/scan-results.json` 的接受紀錄請自己用 `skillctl scan` 重新審過。
3. 複製最接近的 `teams/*.json` 調整成你們的團隊，`skillctl lint` 檢查引用。
4. （選用）分支保護、**Settings → Actions** 允許 Actions 建立 PR、**Settings → Pages** 選 GitHub Actions。不開 Pages 也行，每個人用 `skillctl ui` 在本機看。

hub 只放 skill 和設定，不要放 API key、客戶資料、內部網址或個人路徑。

## 分層設定（後者覆蓋前者）

| 層 | 檔案 | 用途 |
|---|---|---|
| 1 hub | `skill-hub/skillhub.json` | 全部專案的預設與必裝 |
| 2 團隊 | `skill-hub/teams/<團隊>.json` | 該團隊的必裝與建議（專案用 `"team"` 指定） |
| 3 使用者 | `~/.config/skillhub/config.json` | 你個人在每個專案都想要的 |
| 4 專案 | `<project>/.skillhub.json`（進版控） | 這個專案需要的 plugin / skill |
| 5 本機 | `<project>/.skillhub.local.json`（gitignore） | 只在你這台電腦試用 |

欄位：`plugins`、`include`、`exclude`（清單會累加，exclude 最後套用）；
`always_on`、`mode`（`copy` 或 `link`）後者覆蓋前者；`pin: {"name": "1.0.0"}` 固定版本。

## 在專案裡自建的 skill 會自動送進 hub

在任何專案的 skill 資料夾（`.claude/skills/`、`.agents/skills/`、`.cursor/skills/`）自己新增 skill 後，不用手動搬：

1. **偵測**：`init` 會註冊 SessionEnd hook。Claude Code 結束時，hook 發現 hub 還沒有的 skill，就在背景執行 `skillctl adopt`（紀錄在 `~/.skillhub/adopt.log`）。`sync` 和 `doctor` 也會列出這些 skill，`sync` 不會覆蓋它們。
2. **送審**：`adopt` 補齊 frontmatter（版號、owner、`tier: domain`），在暫存 worktree 從 hub 的 `origin/main` 開 `adopt/<name>` 分支，加上 spec.md 與 CHANGELOG 草稿，推上去並用 `gh` 開 PR。不會動到你目前的 hub checkout。
3. **審核**：送出前 `adopt` 先做安全掃描，被擋的不送。hub CI 跑 lint 與安全掃描（有開的話再加 LLM 判讀，見[安全掃描](#安全掃描)）；PR 只改動 `skills/domain/` 時，全部通過就自動合併。動到其他地方的一律等人審。
4. **接手**：合併後在 hub `git pull`，專案再 `skillctl sync`，這個 skill 就改由 hub 管理，之後其他專案也能 `install`。

需要本機有 [GitHub CLI](https://cli.github.com/) 並已 `gh auth login`。在 `.skillhub.json`（或 `.skillhub.local.json`）設定 `"auto_adopt"`：

| 值 | 行為 |
|---|---|
| `"pr"`（預設） | 自動開 PR 送審 |
| `"notify"` | 只寫進 adopt.log，等你手動 `skillctl adopt` |
| `"off"` | 不偵測 |

手動用法：`skillctl adopt`（全部）、`skillctl adopt sql-style`、`--no-pr`（只複製到本機 hub）、`--again`（已收編過，再送一次更新）。

## 團隊必裝

全部專案都要的放在 hub（`skillhub.json` 的必裝 plugin、`always-on` skill）。只有某個團隊要的，寫在 hub 的 `teams/<團隊>.json`：

```json
{
  "description": "前端團隊：查最新框架文件，commit 訊息統一格式。",
  "owners": ["@timmy12335"],
  "required":    { "skills": ["commit-message"], "plugins": ["library-docs"], "agent_plugins": [] },
  "recommended": { "skills": [], "plugins": ["docs-visual"] }
}
```

專案在 `.skillhub.json` 寫 `"team": "frontend"`（可以是清單），或 `skillctl init --team frontend`。之後：

- `sync` 會裝上 `required` 和 `recommended`。`required` 的 skill、組合包、plugin 跟 hub 必裝一樣，專案的 `exclude` 排除不掉。`recommended` 可以排除。
- `doctor` 會檢查團隊必裝是否到位；`skillctl teams` 列出每個團隊的設定。
- `lint`（CI）會檢查團隊檔引用的 skill 和組合包都存在。
- 改 `teams/` 要經過 PR，CODEOWNERS 可以指定各團隊的負責人審。

### 內建的團隊

每個團隊另外都有全部專案共通的 `find-skills`、`skill-papercut` 和 superpowers。

| 團隊 | 必裝 | 建議 |
|---|---|---|
| `backend` 後端 | `backend-kit`：commit-message、**api-breaking-change**（改 API 前檢查破壞性變更與上線順序）、**incident-postmortem**（無責事故報告）；`library-docs`（Context7） | ecc-core、ecc-infra、code-graph |
| `frontend` 前端 | commit-message、`library-docs` | docs-visual |
| `pm` PM | `pm-kit`：**prd-writing**（PRD、使用者故事、Given/When/Then）、**meeting-notes**（決議／待辦／待確認＋會後訊息）；`documents`（docx、pptx、xlsx、pdf） | docs-visual |
| `sales` 業務 | `sales-kit`：**sales-proposal**（提案與報價，金額會重算、不自訂價格）、**customer-followup**（跟進信＋CRM 紀錄）、meeting-notes；`documents` | ecc-content |

粗體是 hub 自己的 domain skill，各有 spec、eval 案例和 CHANGELOG。

| backend | pm | sales |
|---|---|---|
| ![backend 團隊檢視](docs/screenshots/team-backend.jpg) | ![pm 團隊檢視](docs/screenshots/team-pm.jpg) | ![sales 團隊檢視](docs/screenshots/team-sales.jpg) |

（截圖是範例資料。）

### 建議組合（選裝）

必裝和建議之外，每個團隊可以在 `teams/<團隊>.json` 加上 `combos`：依工作情境挑的選裝組合，每項附理由。`sync` 不會自動裝，用一行 `skillctl install` 裝進專案（會寫進 `.skillhub.json`，之後 sync 會一直保留）。

```json
"combos": [
  { "name": "Python 服務", "for": "用 Python／Django 寫的服務",
    "items": { "plugin:ecc-python": "Python 寫法、pytest 測試、Django 慣例" } }
]
```

| 團隊 | 組合 | 安裝 |
|---|---|---|
| backend | Python 服務 | `skillctl install plugin:ecc-python` |
| backend | API 優先開發 | `skillctl install plugin:postman plugin:docs-visual` |
| backend | 部署到 Cloudflare | `skillctl install plugin:cloudflare` |
| frontend | UI 設計品質 | `skillctl install plugin:impeccable` |
| frontend | 前端測試 | `skillctl install plugin:playwright plugin:ecc-frontend` |
| frontend | 改到 API 時 | `skillctl install api-breaking-change` |
| pm | 看懂系統 | `skillctl install plugin:code-graph api-breaking-change` |
| pm | 產品上線溝通 | `skillctl install plugin:ecc-content customer-followup` |
| sales | 提案視覺化 | `skillctl install plugin:docs-visual` |
| sales | 需求交接給 PM | `skillctl install prd-writing` |

`skillctl teams` 會列出每組的安裝指令；看板有「團隊建議組合」區塊，團隊檢視裡也有，按「複製」即可。`lint` 會檢查組合引用的項目存在，並提醒已經是必裝或建議的項目。

![團隊建議組合](docs/screenshots/combos.jpg)


## 使用看板

參考 Uber 的做法，用一個看板讓大家看到：hub 有哪些 skill、各團隊必裝什麼、哪些專案裝了什麼、用了多少次、eval 成績、安全掃描結果，以及「需要處理」清單（掃描被擋、eval 未達標、沒人用的退場候選、專案缺團隊必裝、待處理 papercut）。

### 在本機看（clone 下來就能用）

```bash
skillctl ui                      # 開 http://127.0.0.1:8765/，自動開瀏覽器
skillctl ui --team sales         # 直接切到某個團隊
skillctl ui --port 9000 --no-open
skillctl dashboard --local --open --out site/index.html   # 不開伺服器：產生單一 HTML 直接開
```

- 只綁 `127.0.0.1`。每次重新整理都重讀 hub（含 `telemetry/` 裡大家的回報）和你本機的 `~/.skillhub/usage.jsonl`，不用先 report，也不需要 GitHub Pages 或網路。`--shared-only` 則只看已回報的資料，和線上版相同。
- 上方「檢視」切換全部／各團隊：摘要、需要處理、skill 表、專案表都只看該團隊，並展開必裝與建議（hub skill、外部工具和它帶進來的 skill、Claude Code plugin）和加入指令。網址 `#team=backend` 可以分享或加書籤。
- 版本選單一樣能用，選完複製 `skillctl versions --bump …` 指令到 hub 執行。

### 大家一起看

資料流：

1. **記錄**：hook 每次使用寫一行到 `~/.skillhub/usage.jsonl`（含團隊名稱，不含 prompt）。`sync` 會記下這台電腦有哪些專案用 skill-hub。
2. **回報**：成員在 hub 執行 `skillctl report --pr`，把本機的匿名彙總（每天每個 skill 幾次、各專案裝了哪些 skill、缺哪些團隊必裝）寫成 `telemetry/<代號>.json` 開 PR。只改 `telemetry/` 的 PR 由 CI 自動合併。可以排進每週的 cron。
3. **發佈**：`.github/workflows/dashboard.yml` 在 main 更新時和每天一次執行 `skillctl dashboard`，把單一 HTML 頁發佈到 GitHub Pages。第一次要到 repo **Settings → Pages → Source** 選 **GitHub Actions**。私有 repo 的 Pages 需要付費方案；沒有的話每個人用 `skillctl ui` 在本機看即可。

eval 成績來自各 skill 的 `evals/score.json`（`skillctl eval` 會寫，進版控）；完整輸出 `last_result.json` 不進版控。

## 支援 Claude Code、Codex、Cursor

在 `.skillhub.json` 設定 `"agents": ["claude", "codex", "cursor"]`（預設只有 `claude`），或 `skillctl init --agents claude codex cursor`。

| Agent | skill 資料夾 | hook 設定檔 |
|---|---|---|
| Claude Code | `.claude/skills/` | `.claude/settings.json` |
| Codex | `.agents/skills/` | `.codex/hooks.json`（第一次要用 `/hooks` 信任） |
| Cursor | `.agents/skills/`、`.cursor/skills/`，也讀 `.claude/skills/` | `.cursor/hooks.json` |

每個 skill 在專案裡只有一份實體檔案：只有 Claude（或 Claude＋Cursor）時放 `.claude/skills/`；有 Codex 或沒有 Claude 時放跨 agent 標準位置 `.agents/skills/`，有 Claude 再在 `.claude/skills/` 建 symlink。改了 agents 後 `sync` 會自動搬移。

- hook 是同一支 `.skillhub/hooks/skillhub_usage.py`，以 `--agent` 區分。Codex／Cursor 沒有 Skill 工具，以「讀取 `skills/<name>/SKILL.md`」或輸入 `$name`／`/name` 計為一次使用。
- 同時啟用 Claude 與 Cursor 時不寫 `.cursor/hooks.json`，因為 Cursor 會沿用 Claude Code 的 hook。
- superpowers 只有 Claude Code 能自動宣告；Codex 和 Cursor 要在每台電腦手動安裝一次，`doctor` 會提醒。

## 必裝的 Claude Code plugin

hub 的 `skillhub.json` 用 `agent_plugins` 宣告每個專案都要有的 Claude Code plugin。目前必裝的是
[superpowers](https://github.com/obra/superpowers)（`superpowers@superpowers-marketplace`）。

- `init` / `sync` 會把它寫進專案的 `.claude/settings.json`（僅 Claude Code）（`enabledPlugins` 與 `extraKnownMarketplaces`）。第一次在專案開 Claude Code 時同意安裝即可，隊友 clone 後也會被提示安裝。
- plugin 的檔案不會複製進專案，由 Claude Code 自己安裝與更新。
- `required: true` 只能在 hub 設定，專案或本機用 `exclude_agent_plugins` 也排除不掉。
- 專案可以在 `.skillhub.json` 的 `agent_plugins` 加自己需要的其他 plugin。
- `provides` 列出 plugin 內建的 skill 名稱，hub 裡的 skill 不能同名（lint 會擋），避免兩份指令互相衝突。
- `skillctl doctor` 檢查專案的 skill、hook、必裝 plugin 是否都到位。

## 選用組合包：pstack

[pstack](https://github.com/cursor/plugins/tree/main/pstack) 是 poteto（Lauren Tan）的工程方法 plugin，約 60 個 skill 加 2 個 agent。它和必裝的 superpowers 在 TDD、規劃、驗證、review 上重疊，所以**不放 always-on**，做成選用組合包：

```bash
skillctl install plugin:pstack     # 或 skillctl init --plugins starter pstack
```

- 在 Claude Code 啟用 `pstack@cursor-plugins`（marketplace `cursor/plugins`），指令帶前綴，例如 `/pstack:interrogate`。Cursor 用 `/add-plugin pstack` 手動安裝；目前沒有 Codex 版本。
- 同時安裝 domain skill `pstack-routing` 負責分工：TDD、規劃、除錯、驗證、review 交給 superpowers；`interrogate`、`why`、`how`、`unslop`、`reflect`、`swarm`/`arena` 交給 pstack；`/poteto-mode` 只在你明確要求時用。
- `sync` 和 `doctor` 會檢查重疊是否已由路由 skill 分工；pstack 的 skill 名稱也列入保留名，hub 不能用（例如 `tdd`、`why`）。
- plugin 無法只開其中幾個 skill。若想只用少數幾個，得把它們複製進 hub（MIT 授權，需註明來源並固定版本），但那會變成要自己同步的副本，所以預設不這麼做。

組合包格式也因此擴充：`plugins/<名稱>.json` 可以加 `agent_plugins`，選了組合包才會啟用那些外部 plugin；`overlaps` 標示與哪個 plugin 重疊，`router` 指定負責分工的 skill。

## 外部工具組合包：graphify、archify、GitNexus

有些工具有自己的安裝程式，會自己把 skill 裝進 agent 資料夾。skill-hub 不複製它們，只在組合包裡宣告「要用哪個工具、怎麼裝、裝好會出現哪些 skill」：

| 組合包 | 工具 | 層級 | 用途 | 授權 |
|---|---|---|---|---|
| `code-graph`（`starter` 已包含） | [graphify](https://github.com/Graphify-Labs/graphify) | core | 本機 tree-sitter 程式碼／文件知識圖譜，query / path / explain | Apache-2.0 |
| `library-docs` | [Context7](https://github.com/upstash/context7) | core（不在 starter） | 依版本查最新的函式庫、框架、SDK 文件；用 CLI＋skill（`find-docs`），不裝 MCP | MIT |
| `docs-visual` | [archify](https://github.com/tt-a1i/archify) | domain | 把需求、Mermaid、程式或 PR 畫成互動式 HTML 圖表 | Apache-2.0 |
| `gitnexus` | [GitNexus](https://github.com/abhigyanpatwari/GitNexus) | domain（選用） | 影響分析、diff 影響、安全改名 | **PolyForm Noncommercial** |

```bash
skillctl install plugin:docs-visual
skillctl tools          # 列出缺少的工具與各 agent 的安裝指令
skillctl tools --run    # 直接執行（會跑第三方安裝程式）
```

- 組合包可以用 `extends` 引用其他組合包，`starter` 透過它帶入 `code-graph`。
- 工具安裝的 skill（例如 `graphify`、`archify`、`gitnexus-*`）列入保留名，也不會被當成自建 skill 送去 adopt。
- **同類工具只開一個**：graphify、GitNexus、understand-anything 都是程式碼圖譜，同時開會互搶；Context7 的 CLI 模式（`find-docs`）、MCP 模式（`context7-mcp`）和 ECC 的 `documentation-lookup` 也一樣；playwright 的各種實作、impeccable 和 ui-ux-pro-max 同理。`sync` 和 `doctor` 會警告。
- **Context7**：雲端服務，查詢內容會送到 context7.com，第一次安裝要登入（或 `--api-key`）。因此是 core 但不預設，需要的專案 `skillctl install plugin:library-docs`。CLI 和 MCP 模式只開一個，`doctor` 會警告。安全掃描只掃實際安裝的 `skills/find-docs`（組合包的 `scan` 欄位），不掃整個 monorepo。
- **GitNexus**：非商業授權，商業專案不要用。一律用 `gitnexus analyze --index-only`；不加這個參數它會改寫 CLAUDE.md／AGENTS.md、註冊 hook、安裝 skill，和 skill-hub 搶著管專案設定。

## 盤點清單導入的組合包

2026-11-24 盤點 Claude Code、Codex、Cursor 後，把實際在用的 plugin 與 skill 收成組合包。起始版本是盤點時本機的版本，2026-11-30 一起升到上游最新版（見 [plugins/CHANGELOG.md](plugins/CHANGELOG.md)）：

| 組合包 | 內容 | 層級 | 固定版本 | 備註 |
|---|---|---|---|---|
| `impeccable` | [impeccable](https://github.com/pbakaus/impeccable)（`/impeccable polish`、`audit`、`critique`…） | domain | 4.12.0 | 與 ui-ux-pro-max 重疊，選一個 |
| `ui-ux-pro-max` | [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)（風格、配色、字型、圖表資料庫） | domain | 2.15.0 | 同上 |
| `understand-anything` | [Understand-Anything](https://github.com/Egonex-AI/Understand-Anything)（`/understand` 系列） | domain | 2.9.8 | code-graph 類，和 graphify 只開一個 |
| `cloudflare` | [cloudflare/skills](https://github.com/cloudflare/skills)＋Cloudflare MCP | domain | 1.0.4 | 需要 Cloudflare 帳號 |
| `postman` | [Postman plugin](https://github.com/postmanlabs/postman-plugin) | domain | 2.6.0 | |
| `playwright` | 官方 Playwright MCP plugin | core | 無版本號 | 盤點有 4 種實作，統一用這個；`playwright-skill` 列為同類，重複時 doctor 會警告 |
| `documents` | Anthropic document-skills（xlsx、docx、pptx、pdf） | domain | 1.0.0 | |
| `ecc-core` | ECC 精選：coding-standards、security-review、git-workflow、search-first、api-design、e2e-testing、deep-research、architecture-decision-records、codebase-onboarding、context-budget、strategic-compact、skill-stocktake、agent-sort | core | 2.2.3 | 不在 starter |
| `ecc-frontend` / `ecc-infra` / `ecc-python` / `ecc-content` | ECC 的前端、資料庫與部署、Python、內容社群 skill | domain | 2.2.3 | 其他語言複製 `ecc-python.json` 改 skills |
| `ponytail` | [Ponytail](https://github.com/DietrichGebert/ponytail)（最少但能動的改動、`/ponytail-review`、`/ponytail-audit`、`/ponytail-task-to-pr`） | domain | 5.4.0 | 常駐 hook；和 caveman 同屬 output-style，只開一個 |
| `caveman` | [caveman](https://github.com/JuliusBrussee/caveman) 的精簡語氣 skill（`caveman`、`ultracave`、`megacave`） | domain | 5.1.0 | 只收 skill，不收 CLI／proxy |
| `idea-hunt` | [idea-hunt](https://github.com/ANVEAI/idea-hunt-skill)（用證據找 AI 可取代、有人付錢的工作流程） | domain | 2.0.0 | 給 PM／業務；固定 commit |

- **ECC 不再用 full profile**：組合包用 ECC 的選擇性安裝（`ecc-install --skills …`）只裝列出的 skill，不裝 hooks、agents、commands。和 superpowers 重疊的流程類（`tdd-workflow`、`verification-loop`、`plan`、`blueprint`、`prp-*`、`multi-*`、`orchestrate`、`continuous-learning`）刻意不收；`documentation-lookup` 和 Context7 同類也不收。盤點建議封存的產業類 skill 都沒有收。導入前請先移除本機 2026-04 用 full profile 裝的 ECC，否則同名 skill 會有兩份。
- **ponytail／caveman／idea-hunt**（2026-11-30 加入，都是選用）：ponytail 是常駐 plugin，規定「改完補一個小測試」，和 superpowers 的 TDD（先寫測試）順序不同，要 TDD 的專案用 `/ponytail lite` 或只用 review／audit。caveman 只裝 skill：它的 CLI 會架 proxy 經手所有 API 流量、預設開使用統計，整個 repo 靜態掃描 100/100，所以 `scan` 只掃 `skills/caveman`（0/100）。ponytail 和 caveman 都改輸出風格，同時開會警告。idea-hunt 的 `allowed-tools` 含 Bash／Write，只找題目時可收窄；它叫用的 `last30days`、`office-hours` hub 沒收。
- **superpowers** 已是 hub 必裝，固定 7.0.2。Codex 同時啟用兩份 superpowers、Claude 快取殘留 5.0.7，`skillctl versions` 和 `doctor` 都會列出來。
- **沒有收的**：claude.ai 帳號層的 plugin 與 connector（engineering、design、figma、Notion…）不在 skill-hub 管理範圍；Codex 的 `ob-*`（Obsidian LLM Wiki）是你自建的 skill，在那個專案執行 `skillctl adopt` 送進 hub 即可。

```bash
skillctl install plugin:impeccable        # 前端專案
skillctl install plugin:ecc-core          # 想要 ECC 的通用 skill
skillctl tools                            # ECC 這類工具組合包會列出安裝指令（版本已固定）
```

## 外部 plugin／工具的版本

hub 自己的 skill 用 `SKILL.md` 的 `metadata.version` 和各自的 `CHANGELOG.md` 管版本（CI 會擋「有改但沒升版號」）。外部的 plugin 和工具不在 hub 裡，改成在宣告它的 JSON 記錄：

```json
{ "id": "impeccable@impeccable", "version": "4.1.1", "upstream": "github:pbakaus/impeccable" }
```

- `version`：目前採用、掃描過的版本。工具的安裝指令可以寫 `{version}`（例如 `npm install -g gitnexus@{version}`），會換成這個值，所以每台電腦裝到的都一樣。
- `upstream`：去哪裡查新版。`github:<owner>/<repo>[/<plugin.json 路徑>]`（預設 `.claude-plugin/plugin.json`）、`marketplace:<owner>/<repo>#<plugin>`、`npm:<套件>`、`pypi:<套件>`。沒有版本號的（官方 playwright、archify）留空，`versions` 會標「不追蹤上游」。

```bash
skillctl versions                    # 固定版本＋本機實際裝的版本（Claude／Codex／Cursor 的 plugin 快取、CLI --version）
skillctl versions --check            # 再查上游最新版，標出「有新版」
skillctl versions --bump impeccable  # 改成上游最新（或 --to 4.12.0），寫進 plugins/CHANGELOG.md
skillctl versions --bump ecc         # 同一個套件的組合包（ecc-core、ecc-frontend…）一起改
skillctl versions --bump-all --note "例行更新"
skillctl versions impeccable --available   # 列出可選版本，標出目前固定、最新、本機、曾用
skillctl versions --pick                   # 互動挑選：選項目 → 選版本（也可降版）→ 自動寫 CHANGELOG
```

**選版本的介面**：看板（`skillctl dashboard`，CI 每天發佈到 GitHub Pages）有「外部 plugin／工具版本」區塊，列出每個項目的固定版本、上游最新版、成員本機實際裝的版本（來自 `skillctl report`），以及可選版本的下拉選單。選了版本會產生對應的 `skillctl versions --bump … --to …` 指令，複製到 hub 執行即可。可選版本存在 `plugins/available-versions.json`，由 `skillctl versions --available --save` 更新（看板 CI 每次建置前會自動更新）。上游版本來源：npm／PyPI 列出全部發佈版本，GitHub 列出 tag，marketplace 只有最新版；再加上 CHANGELOG 裡用過的版本，方便回退。

- 改版後舊版本的安全掃描（包含已接受的風險）會失效，`doctor` 會要求 `skillctl scan <key>` 重掃。
- `doctor` 會比對本機版本：本機有和 hub 固定版本不同的版本（舊版殘留、還沒更新、或有人先升了）就提醒。
- **CI**：`skills-ci` 檢查 JSON 格式，且外部版本有改時 `plugins/CHANGELOG.md` 一定要有紀錄。`upstream-versions` 每週一自動查上游，有新版就改版本、寫 CHANGELOG、跑安全掃描，開 `versions/<日期>` PR 給你審（不會自動合併；需在 repo Settings → Actions 允許 Actions 建立 PR）。
- Claude Code 的 plugin 由 Claude Code 自己安裝與更新，`version` 對它是「審核過的版本」而不是強制鎖定；實際版本是否一致靠 `versions`／`doctor` 檢查。

## 安全掃描

skill 本身就是會被 agent 執行的指令和腳本，所以 hub 在三個地方掃描：

| 時機 | 誰執行 | 擋不擋 |
|---|---|---|
| `skillctl adopt` 送審前 | 本機 | 被擋的 skill 不送 PR |
| `skillctl tools --run` 安裝外部工具前 | 本機 | 被擋的工具不安裝 |
| 每個改到 `skills/` 的 PR（CI `security` job） | GitHub Actions | 會擋，自動合併也要它通過 |
| `adopt/` 自動合併 PR（CI `llm-judge` job，選用） | GitHub Actions | 會擋自動合併 |

`skillctl doctor` 會列出每個外部工具與 plugin 的最近掃描結果；沒掃過的會提醒。

### 兩個掃描器，一次用一個

`skillhub.json` 的 `security.scanner` 決定 `skillctl scan` 和 CI `security` job 用哪個（臨時切換：`skillctl scan --scanner cisco` 或 `SKILLHUB_SCANNER=cisco`）：

| | [NVIDIA SkillSpector](https://github.com/NVIDIA/skillspector)（預設） | [Cisco skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) |
|---|---|---|
| 安裝 | `uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git` | `uv tool install cisco-ai-skill-scanner` |
| 判斷方式 | 0–100 風險分數 + SAFE / CAUTION / DO_NOT_INSTALL | 最高嚴重度（INFO…CRITICAL）+ 政策預設 |
| 門檻設定 | `max_score`（預設 50）、`block` | `cisco.fail_on_severity`（預設 high）、`cisco.policy`（預設 low-noise） |
| 輸出 | 兩者都統一成同一格式寫進 `security/scan-results.json` | |

兩個都預設只做本機靜態分析，不送資料給 LLM、不用 API key。`skillctl scan --llm` 或 `"llm": true` 才會加上 LLM 分析（要自己設供應商的 key）。

```bash
skillctl scan                    # 掃 hub 全部 skill
skillctl scan sql-style ./x      # skill 名稱或路徑
skillctl scan tool:archify       # 外部工具（掃它的 repo）
skillctl scan bundle:docs-visual # 組合包裡的 skill、工具、plugin
```

### 誤判怎麼辦

靜態規則會誤判。例如 archify 的 `archify-pr` 在 SkillSpector 拿 60 分（DO_NOT_INSTALL），在 Cisco 被標成 CRITICAL `command_injection`，其實是它本來就要執行 `gh` 和 git 指令。確認後：

```bash
skillctl scan --accept tool:archify --reason "archify-pr 呼叫 gh/git 是預期行為，已讀過 bin/archify-pr.mjs"
```

接受紀錄（理由、誰、日期、當時分數）寫進 `security/scan-results.json`，跟著 PR 讓人審。分數改變或換掃描器後要重新接受。改到這個檔案的 PR 不在 `skills/domain/` 範圍內，所以**一定要人審**，不會被自動合併。

### 自動合併的第二層：Cisco + LLM 判讀（選用）

`adopt/` PR 沒有人看就會合併，而靜態規則只抓到約 8% 的惡意 skill（Cisco 公布的數據；加上 LLM 判讀可到約 67%）。所以這種 PR 可以多跑一層 Cisco 的 [GitHub Action](https://github.com/cisco-ai-defense/skill-scanner/blob/main/docs/github-actions.md)，用 LLM 判讀：

1. repo **Settings → Secrets and variables → Actions**：
   - Secret `SKILL_SCANNER_LLM_API_KEY`：LLM 供應商的 key
   - Variable `SKILL_SCANNER_LLM=true`
   - （選用）Variable `SKILL_SCANNER_LLM_MODEL`，預設 `anthropic/claude-sonnet-5-5`
2. 之後每個 `adopt/` PR 會多一個 `llm-judge` job，HIGH 以上就不自動合併，留給人審。

沒開時這層略過，自動合併只看第一層。一般 PR 不跑這層，避免兩個掃描器重複擋。

## Skill 生命週期

1. **撰寫**：`skillctl new api-review --tier domain` → 填 `spec.md`（可搭配 superpowers 的 `writing-skills`） → `skillctl compile api-review --run` 產生 SKILL.md 草稿
2. **測試**：`skillctl lint api-review`、`skillctl eval api-review`（目標 70–90%）
3. **上架**：開 PR，CI 跑 lint；core/always-on 由 CODEOWNERS 審查；改動必須升版號
4. **改進**：`skillctl stats` 看用量；`skillctl papercut ... --to-eval` 把回報轉成 eval
5. **升級**：`skillctl promote <name>` 檢查條件後搬到上一層
6. **退場**：`skillctl eval <name> --ablation` 顯示沒差 → `skillctl demote <name> --status deprecated` → `retired`

## 分級、升級與退場

skill 在哪個資料夾就是哪一級，新 skill 一律從 `domain` 開始。

```bash
skillctl promote api-review --dry-run   # 只列出升級條件是否通過
skillctl promote api-review             # 全過才會 git mv 到上一層、改 tier、升 minor 版號、寫 CHANGELOG
skillctl demote api-review --status deprecated --reason "ablation 無差異"
skillctl demote api-review --status retired   # 各專案下次 sync 時移除
skillctl demote api-review --to domain        # 降一層
```

| 升級 | 條件（預設） |
|---|---|
| domain → core | lint 無錯、active、有 owner、≥5 個 eval 案例、**目前版本** eval 通過率 ≥70%、30 天內 ≥2 個專案共 ≥10 次使用 |
| core → always-on | 上述全部，加上 ≥8 個案例、跑過 `--ablation` 且有 skill 比沒有好、description ≤300 字元、≥3 個專案共 ≥30 次使用 |

門檻可在 `skillhub.json` 覆蓋，例如 `"promotion": {"core": {"min_uses": 5}}`。條件不全過時可加 `--force`，原因會寫進 CHANGELOG，請在 PR 說明。
使用量來自你本機的 `~/.skillhub/usage.jsonl`，多人團隊要合併紀錄可改送 OTLP（見「遙測」）。

### 讓審查跟著分級（GitHub 設定）

到 repo 的 **Settings → Branches**（或 Rules → Rulesets）替 `main` 開啟：

1. Require a pull request before merging，Required approvals 設 1
2. Require review from Code Owners
3. Require status checks to pass：選 `lint` 和 `security`

`teams/` 可以在 CODEOWNERS 加一行讓各團隊負責人審自己的檔案，例如 `/teams/frontend.json @frontend-lead`。

這樣 `domain/` 有 1 人 review 就能合併，`core/`、`always-on/`、`tools/` 則一定要 CODEOWNERS 裡的人審過。
個人 repo 無法核准自己的 PR，只有自己一人時可先只開第 3 項。

## Eval 案例格式

```json
{"type": "golden|real|self", "prompt": "...", "setup": "（選填）先在沙盒執行的 shell 指令",
 "expect": {
  "triggers": true, "contains": [], "not_contains": [], "regex": [], "tool_order": ["Bash", "Edit"]}}
```

建議比例 golden 5% / real 80% / self 15%。real 案例來自真實請求與 papercut。

## 遙測

hook 只記錄：時間、skill 名稱、版本、觸發來源（agent / 使用者 `/指令`）、團隊名稱、session 與專案的雜湊值。
不記錄 prompt 與檔案內容。設 `SKILLHUB_OTLP_ENDPOINT` 可另外送到 OpenTelemetry collector。

## 公開 repo 安全

這個 hub 是公開 repo，不能提交金鑰、個資或本機路徑。clone 後先執行 `git config core.hooksPath .githooks` 啟用 pre-commit 檢查；CI 的 `public-safety` 會用 gitleaks 與 `tools/check_public.py` 再擋一次。細節見 [CONTRIBUTING.md](CONTRIBUTING.md)。
