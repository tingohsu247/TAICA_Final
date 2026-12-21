import json
from pathlib import Path
import pandas as pd

RAW_DIR = Path("raw")
PROMPT_OUT_DIR = Path("prompts")
PROMPT_OUT_DIR.mkdir(exist_ok=True)

INGEST_TEMPLATE = """你是一位專精於台灣鳥類生態學的「LLM Wiki 知識庫編譯引擎」。
請根據以下觀測統計摘要，嚴格依照指定 YAML Frontmatter 與 Markdown 格式編譯為鳥種頁面（僅輸出 Markdown 內容，勿加開場白）。
若缺少鳴聲或細節，請填入 `待補充` 或 `null`；若標註模糊化，請於備註註明「座標已模糊化保護」。

---
【觀測統計摘要】
{summary}
---
"""


def load_raw_with_meta(file_path: Path):
    """回傳 (DataFrame, monthly_totals dict, total_in_db)"""
    if file_path.suffix == ".json":
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        records = data.get("records", data if isinstance(data, list) else [])
        df = pd.DataFrame(records)
        if "scientific_name" not in df.columns and isinstance(data, dict) and "scientific_name" in data:
            df["scientific_name"] = data["scientific_name"]
        monthly_totals = data.get("monthly_totals") if isinstance(data, dict) else None
        total_in_db = data.get("total_in_db") if isinstance(data, dict) else None
        return df, monthly_totals, total_in_db
    elif file_path.suffix == ".csv":
        return pd.read_csv(file_path), None, None
    return pd.DataFrame(), None, None


def build_summary(
    species_name: str,
    group: pd.DataFrame,
    source_name: str,
    monthly_totals: dict | None = None,
    total_in_db: int | None = None,
) -> str:
    # 欄位自動相容（依你的 raw 欄位調整即可）
    date_col = next((c for c in ["month", "eventDate", "OBSERVATION DATE", "date"] if c in group.columns), None)
    loc_col = next((c for c in ["locality", "county", "LOCALITY", "COUNTY"] if c in group.columns), None)
    lat_col = next((c for c in ["lat", "decimalLatitude", "LATITUDE"] if c in group.columns), None)
    lon_col = next((c for c in ["lon", "decimalLongitude", "LONGITUDE"] if c in group.columns), None)
    ele_col = next((c for c in ["elevation", "minimumElevationInMeters", "ELEVATION"] if c in group.columns), None)

    # 1. 高峰月份（優先使用 TBIA API 回傳的各月真實總筆數 monthly_totals）
    peak_months = "無資料"
    if monthly_totals:
        valid_totals = {
            int(k): int(v)
            for k, v in monthly_totals.items()
            if str(k).isdigit() and int(v) > 0
        }
        if valid_totals:
            top_m = sorted(valid_totals, key=valid_totals.get, reverse=True)[:3]
            peak_months = str(sorted(top_m))
    elif date_col:
        # 先嘗試直接轉成數字（相容 1, "01", "12" 等純月份）
        months = pd.to_numeric(group[date_col], errors="coerce")

        # 若無法直接轉成數字（代表是完整日期如 "2026-01-15"），改用 to_datetime 解析
        if months.isna().all():
            months = pd.to_datetime(group[date_col], errors="coerce").dt.month

        months = months.dropna()
        months = months[(months >= 1) & (months <= 12)]
        if not months.empty:
            top_m = months.value_counts().head(3).index.astype(int).sort_values().tolist()
            peak_months = str(top_m)

    # 2. 前 5 大熱門棲地與平均中心座標
    habitats_lines = []
    if loc_col:
        top_locs = group[loc_col].dropna().value_counts().head(5)
        for loc_name, count in top_locs.items():
            sub = group[group[loc_col] == loc_name]
            if lat_col and lon_col:
                lat_val = pd.to_numeric(sub[lat_col], errors="coerce").mean()
                lon_val = pd.to_numeric(sub[lon_col], errors="coerce").mean()
                coord_str = (
                    f"({lat_val:.4f}, {lon_val:.4f})"
                    if pd.notna(lat_val) and pd.notna(lon_val)
                    else "(無座標)"
                )
            else:
                coord_str = "(無座標)"
            habitats_lines.append(f"  - {loc_name}: {count}筆 {coord_str}")
    habitats_text = "\n".join(habitats_lines) if habitats_lines else "  - 無棲地資料"

    # 3. 檢查模糊化保護的比例（超過 50% 才標記為「是」）
    gen_ratio = 0.0
    if "generalization" in group.columns and len(group) > 0:
        gen_count = group["generalization"].dropna().astype(str).str.strip().ne("").sum()
        gen_ratio = gen_count / len(group)

    gen_note = f"是 ({gen_ratio:.0%})" if gen_ratio > 0.5 else f"否 ({gen_ratio:.0%})"

    # 筆數說明
    count_info = f"抽樣 {len(group)} 筆"
    if total_in_db is not None:
        count_info = f"資料庫總計 {total_in_db} 筆，{count_info}"

    return (
        f"物種/學名: {species_name}\n"
        f"資料來源: {source_name} ({count_info})\n"
        f"高峰月份: {peak_months}\n"
        f"是否含模糊化保護: {gen_note}\n"
        f"前5大熱門棲地:\n{habitats_text}"
    )


def main():
    for file_path in RAW_DIR.glob("*"):
        if file_path.suffix not in [".json", ".csv"]:
            continue
        df, monthly_totals, total_in_db = load_raw_with_meta(file_path)
        if df.empty:
            continue

        sp_col = next(
            (c for c in ["scientific_name", "scientificName", "SCIENTIFIC NAME", "COMMON NAME"] if c in df.columns),
            None,
        )
        if not sp_col:
            df["scientific_name"] = file_path.stem
            sp_col = "scientific_name"

        for sp_name, group in df.groupby(sp_col):
            summary = build_summary(
                str(sp_name),
                group,
                f"raw/{file_path.name}",
                monthly_totals=monthly_totals,
                total_in_db=total_in_db,
            )
            prompt_text = INGEST_TEMPLATE.format(summary=summary)

            safe_name = str(sp_name).replace(" ", "_").replace("/", "_")
            out_file = PROMPT_OUT_DIR / f"{safe_name}.txt"
            out_file.write_text(prompt_text, encoding="utf-8")
            print(f"已產出 Prompt：{out_file}")


if __name__ == "__main__":
    main()