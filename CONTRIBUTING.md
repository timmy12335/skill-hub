# 貢獻須知

## 這是公開 repo：推上去前先想三件事

GitHub 上的公開 repo 會被機器人持續掃描，金鑰推上去幾分鐘內就可能被盜用；就算之後刪掉，git 歷史、fork 與快取裡還在。

**不能提交：**

- 金鑰與憑證：API key、token、密碼、`.env`、私鑰、雲端憑證 JSON
- 個資：真名、私人 email、電話、地址
- 本機資訊：`/Users/<帳號>`、`C:\Users\<帳號>` 這類家目錄路徑、電腦名稱、內網 IP、私人專案名稱
- 盤點清單原始檔（`skill-inventory*.md`）、`.skillhub.local.json`、`.skillhub/` 等本機檔案（已在 `.gitignore`）
- 有資安疑慮的程式：`curl … | sh`、未固定版本的第三方安裝、把 `${{ … }}` 直接展開進 workflow 的 shell

文件範例一律用佔位值：`/Users/you/…`、`alice`、`example.com`、`${{ secrets.NAME }}`。

## 第一次 clone 後：啟用 pre-commit 檢查

```bash
git config core.hooksPath .githooks
brew install gitleaks          # 建議；沒裝也會做基本檢查
```

把自己的真名、本機帳號等「不能出現在 repo 的字串」寫進 `.public-denylist`（一行一個，已在 `.gitignore`，不會被提交），pre-commit 會一併擋下。

手動檢查：

```bash
python3 tools/check_public.py --all       # 目前所有檔案
python3 tools/check_public.py --history   # 整個 git 歷史
```

誤判時在該行加上 `public-check: allow`。

## CI 防護

`.github/workflows/public-safety.yml` 在每次 push、PR 與每週排程跑 gitleaks（完整歷史）與 `tools/check_public.py`，找到就失敗。

## 不小心推上去了怎麼辦

1. **先撤銷／更換那把金鑰**，這一步最重要；刪檔或改歷史都救不回已外流的金鑰。
2. 再用 `git filter-repo` 清掉歷史並 force push，並請 GitHub Support 清除快取的 PR／commit 檢視。
