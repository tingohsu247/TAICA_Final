import calendar
import json
import sys
from pathlib import Path
import requests

BASE_URL = "https://tbiadata.tw/api/v2/occurrence"

def extract_total(data: dict) -> int:
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    return (
        meta.get("total")
        or data.get("total")
        or data.get("count")
        or len(data.get("data", []))
    )

def fetch_species_summary(scientific_name: str, year: int = 2025, per_month_limit: int = 50):
    all_records = []
    monthly_totals = {}

    for month in range(1, 13):
        last_day = calendar.monthrange(year, month)[1]
        # 轉成官方文件要求的 YYYYMMDD 區間格式
        date_range = f"{year}{month:02d}01,{year}{month:02d}{last_day:02d}"

        params = {
            "name": scientific_name,
            "taxonGroup": "鳥類",
            "eventDate": date_range,   # ← 改用 eventDate
            "limit": per_month_limit,
        }
        resp = requests.get(BASE_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        month_total = int(extract_total(data))
        monthly_totals[str(month)] = month_total

        records = data.get("data", [])
        for r in records:
            all_records.append({
                "month": r.get("month") or month,
                "county": r.get("county"),
                "locality": r.get("locality"),
                "lat": r.get("standardLatitude") or r.get("decimalLatitude"),
                "lon": r.get("standardLongitude") or r.get("decimalLongitude"),
                "generalization": r.get("dataGeneralizations"),
                "datasetName": r.get("datasetName"),
            })
        print(f"  {scientific_name} - {month:2d}月 ({date_range})：總計 {month_total} 筆（抓取 {len(records)} 筆座標）")

    Path("raw").mkdir(exist_ok=True)
    out_path = Path(f"raw/tbia_{scientific_name.replace(' ', '_')}.json")

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "scientific_name": scientific_name,
            "year": year,
            "source": "TBIA API V2",
            "total_in_db": sum(monthly_totals.values()),
            "total_fetched": len(all_records),
            "monthly_totals": monthly_totals,
            "records": all_records,
        }, f, ensure_ascii=False, indent=2)

    print(f"完成！已存入 {out_path}（{year}年總計 {sum(monthly_totals.values())} 筆，抓取 {len(all_records)} 筆座標）")

if __name__ == "__main__":
    sp = sys.argv[1] if len(sys.argv) > 1 else "Ardea cinerea"
    fetch_species_summary(sp)