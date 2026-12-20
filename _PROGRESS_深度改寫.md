# Oudzoo 深度改寫進度（2026-12-20）

站台：https://oudzoo.com ｜ 專案：Cloudflare Pages `oudzoo`
建置：`cd generator; python build.py` ｜ 部署：`robocopy` 乾淨 `_deploy\` → `wrangler pages deploy . --project-name=oudzoo --branch=main --commit-dirty=true`

## 覆蓋機制（重要）

新增批次檔 `bodies_deep_appraisal.py`（或 `bodies_deep_quality.py` …），
必須在 `bodies_all.py` **檔尾** 的 `for _mod in (...)` 清單加入檔名，才會蓋掉舊版。

```python
for _mod in ("bodies_deep_appraisal", "bodies_deep_quality"):
```

## 批次狀態

| 批次 | 分類 | 篇數 | 狀態 |
|---|---|---|---|
| 0 | 基準 | water-test（1260 字／9 節） | ✅ 完成 |
| 1 | 鑑賞辨偽 | 12 篇（含 water-test） | ✅ 已上線 2026-12-20 |
| 2 | 品級與品質 | 12 篇 | ⬜ 待寫 |
| 3 | 香品形式 | 18 篇 | ⬜ |
| 4 | 品香與香道 | 13 篇 | ⬜ |
| 5 | 產業與市場 | 11 篇 | ⬜ |
| 6 | 法規與保育 | 5 篇 | ⬜ |
| 7 | 歷史與文化 | 10 篇 | ⬜ |
| 8 | 沉香基礎 | 6 篇（4 篇已達標，6 篇待補） | ⬜ |
| 9 | 植物與樹種 | 13 篇（5 篇達標，8 篇待補） | ⬜ |
| 10 | 結香與形成 | 9 篇 | ⬜ |
| 11 | 產區品系 | 28 篇 | ⬜ |

## 批次 1 內容規格（可沿用）

- 1100–1500 字、8–9 個 H2、每節 2–3 段（每段 70–140 字）
- 必含：原理數字（密度、溫度、粒徑、比例）、A/B/C 實測案例（克重＋判定＋價差）、常見誤差、現場操作
- 小結標題直接寫結論，不寫「總結」
- 禁止套版：每篇破題角度不同（總綱／解剖／嗅覺／燃燒／估算法／分級語言／產業鏈／工藝／染色化學／產地經濟／儀器證據）

## 檢查工具

- `python _audit.py`：列出各分類字數與節數
- `python _simp2.py`：掃描 `bodies_deep*.py` 是否混入簡體字（回報「OK: 無簡體字」）
- `node _shots\shot_full.js <url> <out.png> 1440`：全頁長截圖

## 已知事項

- `bodies_all.py` 內有兩段重複的 `from bodies_deep import ...`，功能無害但可清理。
- 百度主動推送尚未填 token（`push_config.json`），IndexNow 正常（HTTP 200）。
- 內容更新不會自動觸發 `maybe_push`（它只比對 URL 是否推過）；改版後建議手動推送被改的 URL，範例見 `_push11.py`。
