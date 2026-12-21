# 台灣鳥類互動棲地地圖 — 自動化編譯規範 (AGENTS.md)

本文件定義「台灣鳥類生態資料編譯與互動棲地地圖」專案中，Agent 執行 **`PDF → GeoJSON`** 自動化資料管線的標準作業規範。

---

## 一、專案目錄與資料流向

```text
TAICA_FinalProject/
├── AGENTS.md                 # 本規範文件（Agent 編譯與維護準則）
├── AGENT_WORKFLOW.md         # PDF → GeoJSON 六步驟自動化工作流定義
├── README.md                 # 專案總覽與使用說明
├── raw/
│   ├── pdfs/                 # 原始鳥類文獻 PDF（唯讀來源）
│   └── tbia_*.json           # fetch_tbia.py 抓取之 TBIA API 空間與月度統計
├── prompts/                  # raw_to_prompt.py 產出之物種統計摘要
├── species/                  # 鳥種結構化頁面（含 YAML Frontmatter 與 geo_points）
├── habitats/                 # 棲地反向連結頁面（彙整各棲地出現鳥種）
├── fetch_tbia.py             # TBIA V2 API 逐月統計與座標抓取腳本
├── raw_to_prompt.py          # 觀測資料統計摘要轉換腳本（高峰月份、前 5 大熱點）
├── md_to_geojson.py          # Markdown YAML → GeoJSON 轉譯腳本
├── habitats.geojson          # 供前端地圖渲染的 GeoJSON 圖層資料
└── index.html                # HTML5 + Tailwind CSS + Leaflet.js 互動地圖前端
```

> **核心原則**：`raw/pdfs/` 為唯讀原始文獻來源，Agent **嚴禁修改或刪除**原始 PDF；所有生態資訊抽取、TBIA 空間整合、Markdown 編譯與 GeoJSON 轉譯皆依標準管線執行。

---

## 二、核心管線：`PDF → GeoJSON`

1. **文獻抽取 (`raw/pdfs/*.pdf`)**：擷取 PDF 文字，辨識台灣鳥種學名與中文俗名，抽取形態特徵、鳴聲與行為、居留型態、海拔與棲地、繁殖／遷徙季節及文獻出處。
2. **空間統計抓取 (`fetch_tbia.py` + `raw_to_prompt.py`)**：
   - 依學名透過 TBIA V2 API 逐月抓取全年觀測總數（`monthly_totals`）與抽樣座標，存為 `raw/tbia_<safe_name>.json`。
   - 執行 `raw_to_prompt.py` 產出 `prompts/<safe_name>.txt`，取得真實高峰月份、模糊化保護比例（超過 50% 判定為「是」）與前 5 大熱門棲地中心座標。
3. **鳥種頁面編譯與增量更新 (`species/<中文俗名>.md`)**：
   - 結合 PDF 文獻與 TBIA 統計，嚴格依 `AGENT_WORKFLOW.md` 的 YAML Frontmatter 與 Markdown 格式寫入或增量更新。
   - 若已存在舊檔，禁止覆蓋舊有論述，應保留並補齊缺失欄位；若文獻與統計出現矛盾，於 `## 4. 學術爭議與資料差異` 使用 `> [!WARNING] 學術爭議 / 資料差異` 區塊並列雙方來源。
4. **棲地反向連結同步 (`habitats/<棲地名稱>.md`)**：依所有鳥種 `geo_points` 自動建立或更新對應棲地頁面，記錄代表座標與出現鳥種清單。
5. **GeoJSON 轉譯與驗證 (`md_to_geojson.py` → `habitats.geojson`)**：
   - 解析 `species/*.md` 的 `geo_points` 產出 `habitats.geojson`。
   - 確保每筆 `feature.properties` 皆包含 `md_path`（如 `"species/八哥.md"`），供 `index.html` 點擊標記時載入完整內容。

---

## 三、命名與格式規範

- **檔名**：鳥種與棲地頁面使用繁體中文常用名（如 `species/台灣藍鵲.md`、`habitats/陽明山國家公園.md`）。
- **日期格式**：統一使用 `YYYY-MM-DD`（ISO 8601）。
- **座標格式**：YAML 中 `lat`、`lon` 使用 WGS84 十進位度數；GeoJSON `coordinates` 依標準使用 `[lon, lat]`。
- **YAML 縮排**：`geo_points` 每個項目 `- habitat:` 下方以 4 個空白縮排 `lat:`、`lon:`、`season:`。

---

## 四、指定工作流觸發規範

- 當使用者提到「請依照 AGENT_WORKFLOW.md，處理 raw/pdfs/你的檔名.pdf」（或處理 `raw/pdfs/` 內新增／全部 PDF）時，依照 `AGENT_WORKFLOW.md` 全自動連續執行 Step 1–6。
