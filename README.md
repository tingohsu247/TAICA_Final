# 台灣鳥類生態編譯暨互動棲地地圖平台 (`PDF → GeoJSON`)

本專案打造專屬台灣鳥類的自動化資料編譯與互動地圖視覺化管線：從原始鳥類文獻 PDF 出發，結合 **TBIA（台灣生物多樣性資訊聯盟）API** 的全年觀測統計與空間座標，自動編譯為結構化 Markdown 實體頁面，最終轉譯為 **GeoJSON** 驅動 **Leaflet.js** 互動棲地地圖。

## 核心流程 (`PDF → GeoJSON`)

1. **文獻攝入 (`raw/pdfs/`)**：放入鳥類圖鑑、調查報告或百科 PDF，由 Agent 抽取學名、形態特徵、鳴聲、行為習性與季節分布。
2. **空間統計 (`fetch_tbia.py` → `raw_to_prompt.py`)**：依學名向 TBIA V2 API 逐月抓取全年觀測筆數與抽樣座標，產出各鳥種的高峰月份、模糊化保護比例及前 5 大熱門棲地中心座標。
3. **結構化編譯 (`species/*.md` & `habitats/*.md`)**：整合文獻知識與空間統計，產出標準 YAML Frontmatter 鳥種頁與棲地反向連結頁，並標記學術爭議與資料差異。
4. **地圖轉譯 (`md_to_geojson.py` → `habitats.geojson`)**：將結構化棲地座標導出為包含 `md_path` 的 GeoJSON，供前端即時渲染與點擊查閱。

## 專案檔案結構

- [AGENTS.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/AGENTS.md)：Agent 編譯與格式規範。
- [AGENT_WORKFLOW.md](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/AGENT_WORKFLOW.md)：`PDF → GeoJSON` 六步驟自動化工作流。
- [fetch_tbia.py](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/fetch_tbia.py)：TBIA V2 API 逐月觀測統計與座標抓取腳本。
- [raw_to_prompt.py](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/raw_to_prompt.py)：統計摘要產生器（計算高峰月份與前 5 大熱點）。
- [md_to_geojson.py](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/md_to_geojson.py)：`species/*.md` 轉譯為 `habitats.geojson` 的腳本。
- [habitats.geojson](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/habitats.geojson)：轉譯後之空間點位圖層。
- [index.html](file:///c:/Users/User/Desktop/TAICA/TAICA_FinalProject/index.html)：HTML5 + Tailwind CSS + Leaflet.js 互動棲地地圖（支援關鍵字、居留型態、高峰月份多維篩選）。

## 快速使用

1. **新增文獻**：將鳥類 PDF 放入 `raw/pdfs/`，指示 Agent 依照 `AGENT_WORKFLOW.md` 處理檔案即可自動完成編譯與 GeoJSON 更新。
2. **啟動互動地圖**：於專案根目錄啟動本地靜態伺服器後開啟瀏覽器瀏覽：
   ```powershell
   python -m http.server 8000
   ```
   開啟 `http://localhost:8000/index.html` 即可檢視互動棲地地圖。
