import json
import re
from pathlib import Path
import frontmatter

SPECIES_DIR = Path("species")
OUT_GEOJSON = Path("habitats.geojson")


def extract_fallback(text: str, stem: str, md_path: str = "") -> list:
    """當 YAML Frontmatter 缺少 --- 或縮排跑掉時，改用 Regex 直接萃取"""
    def get_str(key: str, default: str = "") -> str:
        m = re.search(rf'^[-\s]*{key}:\s*["\']?([^"\'\r\n]+)["\']?', text, re.MULTILINE)
        return m.group(1).strip() if m else default

    # 萃取 peak_months: [2, 3, 6]
    peak_months = []
    pm_match = re.search(r'peak_months:\s*\[([^\]]*)\]', text)
    if pm_match:
        peak_months = [int(x.strip()) for x in pm_match.group(1).split(",") if x.strip().isdigit()]

    sp_id = get_str("id", stem)
    name_zh = get_str("name_zh", stem)
    status_tw = get_str("status_tw", "未知")

    # 萃取每一組 habitat + lat + lon + season
    pattern = re.compile(
        r'habitat:\s*["\']?([^"\'\r\n]+)["\']?\s*'
        r'[-\s]*lat:\s*([0-9.\-]+)\s*'
        r'[-\s]*lon:\s*([0-9.\-]+)'
        r'(?:\s*[-\s]*season:\s*["\']?([^"\'\r\n]+)["\']?)?',
        re.MULTILINE,
    )

    features = []
    for m in pattern.finditer(text):
        habitat_raw, lat_str, lon_str, season_raw = m.groups()
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(lon_str), float(lat_str)],
            },
            "properties": {
                "id": sp_id,
                "name_zh": name_zh,
                "status_tw": status_tw,
                "peak_months": peak_months,
                "habitat": habitat_raw.replace("[[", "").replace("]]", "").strip(),
                "season": season_raw.strip() if season_raw else "全年",
                "md_path": md_path or f"species/{stem}.md",
            },
        })
    return features


def main():
    features = []

    for md_file in SPECIES_DIR.glob("*.md"):
        raw_text = md_file.read_text(encoding="utf-8-sig").lstrip()
        if raw_text.startswith("```"):
            raw_text = "\n".join(raw_text.splitlines()[1:])

        file_features = []

        # 1. 先嘗試標準 python-frontmatter 解析
        try:
            post = frontmatter.loads(raw_text)
            meta = post.metadata
            geo_points = meta.get("geo_points", [])
            if isinstance(geo_points, list):
                for pt in geo_points:
                    if isinstance(pt, dict):
                        lat = pt.get("lat") if pt.get("lat") is not None else pt.get("latitude")
                        lon = pt.get("lon") if pt.get("lon") is not None else pt.get("longitude")
                        if lat is not None and lon is not None:
                            file_features.append({
                                "type": "Feature",
                                "geometry": {
                                    "type": "Point",
                                    "coordinates": [float(lon), float(lat)],
                                },
                                "properties": {
                                    "id": meta.get("id", md_file.stem),
                                    "name_zh": meta.get("name_zh", md_file.stem),
                                    "status_tw": meta.get("status_tw", "未知"),
                                    "peak_months": meta.get("peak_months", []),
                                    "habitat": str(pt.get("habitat", "")).replace("[[", "").replace("]]", ""),
                                    "season": pt.get("season", "全年"),
                                    "md_path": f"species/{md_file.name}",
                                },
                            })
        except Exception:
            pass

        # 2. 若標準解析沒抓到任何點位，改用 Regex 容錯萃取
        if not file_features:
            file_features = extract_fallback(raw_text, md_file.stem, f"species/{md_file.name}")

        print(f"{md_file.name}: 讀取到 {len(file_features)} 個點位")
        features.extend(file_features)

    geojson = {"type": "FeatureCollection", "features": features}
    OUT_GEOJSON.write_text(json.dumps(geojson, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已生成 {OUT_GEOJSON}（共 {len(features)} 個棲地點位）")


if __name__ == "__main__":
    main()