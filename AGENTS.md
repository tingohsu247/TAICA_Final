# 台灣鳥類 LLM Wiki — 知識引擎規範 (AGENTS.md)

本文件定義「台灣鳥類 LLM Wiki 與互動棲地地圖」專案中，LLM Agent 維護知識庫的標準作業規範。本架構借鑑 Andrej Karpathy 的 **LLM Wiki** 模式，將原始文獻編譯為持續演化、具備高密度雙向連結的結構化知識網。

---

## 一、三層架構與目錄職責

```text
TAICA_FinalProject/
├── AGENTS.md                 # 本規範文件（LLM 編譯與維護準則）
├── README.md                 # 專案總覽與使用說明
├── raw/                      # 【第一層：原始資料】唯讀、不可變動之原始文獻
│   └── README.md             # 原始資料收錄格式與來源說明
├── templates/                # 標準化 Markdown + YAML 實體模板
│   ├── species.md            # 鳥種實體頁面模板
│   ├── habitat.md            # 棲地／賞鳥熱點頁面模板
│   └── topic.md              # 生態議題／分類爭議頁面模板
└── wiki/                     # 【第二層：知識圖譜】LLM 維護之 Obsidian 相容 Wiki
    ├── index.md              # 全域內容索引（依分類與狀態組織）
    ├── log.md                # 時間軸操作日誌（只增不減，Append-only）
    ├── species/              # 鳥種實體頁面（檔名建議：中文俗名.md）
    ├── habitats/             # 棲地與觀測熱點頁面（含經緯度座標）
    ├── taxa/                 # 科別／目別分類綜述頁面
    └── topics/               # 遷徙路線、鳴聲辨識、保育與學術爭議專題
```

> **核心原則**：`raw/` 為唯一事實來源（Source of Truth），Agent **嚴禁修改或刪除** `raw/` 內的原始檔案；所有知識編譯、摘要、交叉比對與連結擴散皆發生在 `wiki/` 中。

---

## 二、核心工作流 (Workflows)

### 1. 文獻攝入 (Ingest)
當 `raw/` 新增鳥類調查報告、eBird 匯出資料（CSV/JSON）、中華鳥會紀錄或學術文獻時，執行以下步驟：
1. **讀取與解析**：讀取 `raw/` 中的新檔案，辨識來源（Author / Dataset / Date / Reliability）。
2. **結構化抽取**：
   - **形態特徵**：羽色、體長、雌雄／幼成鳥差異、辨識關鍵（Field Marks）。
   - **鳴聲特徵**：叫聲（Call）、鳴唱（Song）描述、頻率或音節特徵。
   - **季節居留型態**：`特有種`、`特有亞種`、`留鳥`、`冬候鳥`、`夏候鳥`、`過境鳥`、`迷鳥`、`逸出種`。
   - **地理與棲地**：觀測熱點名稱、縣市、海拔範圍（m）、棲地類型、**WGS84 經緯度座標** `[lat, lng]`。
3. **知識擴散與雙向連結**：
   - 依據 `templates/` 建立或更新 `wiki/species/` 與 `wiki/habitats/` 頁面。
   - 建立高密度 Obsidian 雙向連結（如 `[[大雪山林道]]`、`[[畫眉科]]`、`[[台灣特有種]]`）。
   - 一個來源通常會同時更新多篇實體與棲地頁面（例如一筆調查紀錄同時更新 1 個棲地與多個鳥種）。
4. **學術爭議標記**：
   - 若不同文獻對分類地位（如獨立種 vs. 亞種）、分布海拔或居留型態出現矛盾，**不可靜默覆蓋**，必須保留雙方觀點並加上 `#controversy` 標籤，於 `爭議與備註` 區塊註明出處與年份。
5. **更新索引與日誌**：
   - 更新 `wiki/index.md`（新增條目與簡述）。
   - 於 `wiki/log.md` 末尾追加一筆 `ingest` 紀錄。

### 2. 知識查詢 (Query)
- 查詢時優先閱讀 `wiki/index.md` 定位相關頁面，再讀取具體 `wiki/` 檔案進行綜合回答。
- 回答須附帶內部頁面連結與原始資料來源。
- 若查詢產生了有價值的跨鳥種比較、季節遷徙分析或爭議整理，應將結果編譯為新頁面存入 `wiki/topics/` 並更新 `index.md` 與 `log.md`。

### 3. 知識庫體檢 (Lint)
定期或於大量攝入後檢查知識庫一致性：
- **斷鏈與孤島檢查**：確認所有 `[[wikilink]]` 皆有對應頁面，且無未連結的孤立頁面。
- **YAML 欄位完整性**：檢查 `species` 是否具備 `residency`、`family`、`habitats`；檢查 `habitats` 是否具備有效 `coordinates: [lat, lng]`（台灣本島及離島大致範圍：緯度 `21.5–26.5`，經度 `118.0–122.5`）。
- **矛盾偵測**：比對新舊資料，確認未標記的衝突事實並補上 `#controversy`。
- **索引同步**：確認 `wiki/index.md` 與 `wiki/` 實際檔案一致。

### 4. 地圖轉譯 (GeoJSON Export)
- 前端互動地圖（Leaflet.js）依賴從 `wiki/habitats/` 與 `wiki/species/` YAML 元資料轉譯出的 GeoJSON。
- 維護頁面時，務必保持 `coordinates`、`seasonality`、`residency`、`elevation_m` 等 YAML 欄位格式精確且機器可讀。

---

## 三、命名與格式規範

- **檔名**：使用繁體中文常用名（如 `wiki/species/台灣藍鵲.md`、`wiki/habitats/鰲鼓濕地.md`），避免特殊字元與空白。
- **日期格式**：統一使用 `YYYY-MM-DD`（ISO 8601）。
- **座標格式**：統一使用 **WGS84 十進位度數** `[緯度, 經度]`（例如 `[24.254, 120.952]`）。
- **連結語法**：使用 Obsidian 雙向連結 `[[頁面名稱]]` 或 `[[頁面名稱|顯示文字]]`。

---

## 四、指定工作流觸發規範

- 當使用者提到「請依照 AGENT_WORKFLOW.md，處理 raw/pdfs/你的檔名.pdf」時，依照 `AGENT_WORKFLOW.md` 處理檔案。
