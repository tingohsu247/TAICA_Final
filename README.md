# 台灣鳥類 LLM Wiki 與互動棲地地圖平台

本專案借鑑 Andrej Karpathy 的 **LLM Wiki** 模式，打造專屬台灣鳥類的「結構化知識庫暨互動棲地地圖平台」，將零散的鳥類調查文獻、eBird 紀錄與鳥會觀測資料，編譯為持續演化、具備高密度雙向連結的 Markdown/YAML 知識網，並透過 GeoJSON 驅動前端互動棲地地圖。

## 專案架構

- [AGENTS.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/AGENTS.md)：LLM Wiki 編譯規範（Ingest / Query / Lint / GeoJSON Export 工作流與格式準則）。
- `raw/`：原始文獻收錄區（唯讀、不可變動）。請見 [raw/README.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/raw/README.md)。
- `templates/`：標準化 Markdown + YAML 元資料模板（`species.md`、`habitat.md`、`topic.md`）。
- `wiki/`：Obsidian 相容之結構化知識圖譜。
  - [wiki/index.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/wiki/index.md)：知識庫總索引。
  - [wiki/log.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/wiki/log.md)：時間軸操作日誌。
  - `wiki/species/`：鳥種實體頁面。
  - `wiki/habitats/`：棲地與賞鳥熱點頁面（含 WGS84 座標）。
  - `wiki/taxa/`：分類科別綜述頁面。
  - `wiki/topics/`：遷徙、保育、聲學與學術爭議專題頁面。

## 快速開始

1. **開啟知識庫**：可使用 Obsidian 直接將 `wiki/` 目錄開啟為 Vault，檢視雙向連結與知識圖譜。
2. **放入原始資料**：將鳥類調查報告、eBird CSV 或鳥會紀錄存入 `raw/`。
3. **執行文獻攝入 (Ingest)**：指示 LLM Agent 依照 `AGENTS.md` 規範解析 `raw/` 內的新資料，自動編譯至 `wiki/` 並更新索引與日誌。
4. **地圖轉譯與前端視覺化**：將 `wiki/` 內的結構化棲地與觀測座標導出為 GeoJSON，連動 Leaflet.js 互動地圖（後續開發階段）。
