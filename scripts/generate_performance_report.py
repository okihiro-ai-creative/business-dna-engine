#!/usr/bin/env python3
"""
generate_performance_report.py

YouTubeアナリティクスの表データCSVから、以下を一括実行するスクリプト。
  1. 2軸パフォーマンスレポートの生成（MDファイル）
  2. 上位サムネイル画像の自動ダウンロード（APIなし）

【2軸の定義】
  - インパクト軸: 推定クリック数（インプレッション × CTR）
  - 効率軸: CTR (%)

【実行例】
  # レポート生成のみ
  python scripts/generate_performance_report.py --table "<downloads folder>\\表データ.csv"

  # レポート生成 + サムネイルダウンロード
  python scripts/generate_performance_report.py --table "<downloads folder>\\表データ.csv" --download

【出力】
  レポート : <business dna output folder>\\06_Metrics\\youtube_high_performance_report.md
  サムネイル: <business dna output folder>\\06_Metrics\\Winners_YYYY-MM\\01_Impact_Clicks\\
                                                                          02_Efficiency_CTR\\
"""

import sys
import csv
import time
import argparse
import os
import urllib.request
from pathlib import Path
from datetime import datetime

OUTPUT_FILE = Path(os.environ.get("BUSINESS_DNA_ROOT", Path(__file__).parent.parent / "output" / "_Business_DNA")) / "06_Metrics" / "youtube_high_performance_report.md"
SHORT_THRESHOLD_SECONDS = 120
MIN_IMPRESSIONS = 100


def parse_duration_to_seconds(duration_str):
    if not duration_str:
        return 0
    parts = duration_str.strip().split(":")
    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
    except ValueError:
        pass
    return 0


def safe_float(val):
    try:
        return float(str(val).replace(",", "").strip())
    except (ValueError, TypeError):
        return 0.0


def safe_int(val):
    try:
        return int(str(val).replace(",", "").strip())
    except (ValueError, TypeError):
        return 0


def load_table_data(filepath):
    videos = []
    with open(filepath, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            video_id = row.get("コンテンツ", "").strip()
            title = row.get("動画のタイトル", "").strip()
            if not video_id or not title or video_id == "合計":
                continue

            duration_str = row.get("長さ", "0") or "0"
            try:
                duration_sec = int(duration_str)
            except ValueError:
                duration_sec = parse_duration_to_seconds(duration_str)
            if 0 < duration_sec < SHORT_THRESHOLD_SECONDS:
                continue

            impressions = safe_int(row.get("インプレッション数", "0"))
            ctr = safe_float(row.get("インプレッションのクリック率 (%)", "0"))
            estimated_clicks = round(impressions * ctr / 100)

            videos.append({
                "video_id": video_id,
                "title": title,
                "impressions": impressions,
                "ctr": ctr,
                "estimated_clicks": estimated_clicks,
            })
    return videos


def sanitize_filename(title, max_len=50):
    """ファイル名に使えない文字を除去"""
    keep = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -_【】")
    return "".join(c for c in title if c in keep or ord(c) > 127).strip()[:max_len]


def download_thumbnail(video_id, title, prefix, rank, metric_str, output_dir):
    """APIなしでYouTubeサムネイルをダウンロード"""
    qualities = ["maxresdefault", "sddefault", "hqdefault"]
    for quality in qualities:
        url = f"https://img.youtube.com/vi/{video_id}/{quality}.jpg"
        safe_title = sanitize_filename(title)
        filename = f"{prefix}_{rank:02d}_[{metric_str}]_{safe_title}.jpg"
        file_path = output_dir / filename
        try:
            urllib.request.urlretrieve(url, file_path)
            # maxresdefaultが存在しない場合は小さい画像が返るため、サイズチェック
            if file_path.stat().st_size < 5000 and quality != qualities[-1]:
                file_path.unlink()
                continue
            print(f"  ✅ {filename}")
            return
        except Exception as e:
            continue
    print(f"  ❌ ダウンロード失敗: {video_id} ({title[:30]})")


def main():
    parser = argparse.ArgumentParser(description="2軸サムネイルパフォーマンスレポートを生成する")
    parser.add_argument("--table", required=True, help="表データCSVのパス")
    parser.add_argument("--top", type=int, default=20, help="ランキング表示件数（デフォルト: 20）")
    parser.add_argument("--download", action="store_true", help="上位サムネイルを自動ダウンロードする")
    args = parser.parse_args()

    table_csv = Path(args.table)
    if not table_csv.exists():
        print(f"❌ 表データCSVが見つかりません: {table_csv}")
        sys.exit(1)

    print("【サムネイルパフォーマンスレポート生成】")
    print(f"  > 表データ: {table_csv}")

    videos = load_table_data(table_csv)
    print(f"  > {len(videos)} 件の長尺動画を検出（ショート除外済み）")

    top_n = args.top
    by_clicks = sorted(videos, key=lambda x: x["estimated_clicks"], reverse=True)
    by_ctr = sorted(
        [v for v in videos if v["impressions"] >= MIN_IMPRESSIONS],
        key=lambda x: x["ctr"],
        reverse=True
    )

    # レポート生成
    now = datetime.now()
    output = "# YouTube サムネイル性能 総合レポート\n"
    output += f"生成日時: {now.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    output += "> [!TIP]\n"
    output += "> **クリック数**は「サムネイルがどれだけ人を呼んだか」を、**CTR**は「サムネイルのデザインがどれだけ魅力的か」を表します。\n\n"

    output += f"## 🚀 総合インパクトランキング (クリック数順)\n"
    output += "「数」でチャンネル成長を牽引したサムネイルです。\n\n"
    output += "| 順位 | 推定クリック数 | CTR | インプレッション | タイトル |\n"
    output += "| :--- | :--- | :--- | :--- | :--- |\n"
    for i, v in enumerate(by_clicks[:top_n], 1):
        output += f"| {i} | {v['estimated_clicks']:,} | {v['ctr']}% | {v['impressions']:,} | {v['title']} |\n"

    output += f"\n## 🎯 サムネイル設計効率ランキング (CTR順)\n"
    output += f"インプレッション数に関わらず「クリックさせる力」が最も強いデザインです。（インプレッション{MIN_IMPRESSIONS:,}件以上に限定）\n\n"
    output += "| 順位 | CTR (%) | クリック数 | インプレッション | タイトル |\n"
    output += "| :--- | :--- | :--- | :--- | :--- |\n"
    for i, v in enumerate(by_ctr[:top_n], 1):
        output += f"| {i} | {v['ctr']}% | {v['estimated_clicks']:,} | {v['impressions']:,} | {v['title']} |\n"

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"\n✅ レポート生成完了: {OUTPUT_FILE}")

    # サムネイルダウンロード
    if args.download:
        month_str = now.strftime("%Y-%m")
        base_dir = OUTPUT_FILE.parent / f"Winners_{month_str}"
        impact_dir = base_dir / "02_Impact_Clicks"
        efficiency_dir = base_dir / "01_Efficiency_CTR"
        impact_dir.mkdir(parents=True, exist_ok=True)
        efficiency_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n📥 インパクト上位{top_n}枚をダウンロード中...")
        for i, v in enumerate(by_clicks[:top_n], 1):
            download_thumbnail(
                v["video_id"], v["title"],
                "Impact", i, f"{v['estimated_clicks']}clicks",
                impact_dir
            )
            time.sleep(0.3)

        print(f"\n📥 CTR上位{top_n}枚をダウンロード中...")
        for i, v in enumerate(by_ctr[:top_n], 1):
            download_thumbnail(
                v["video_id"], v["title"],
                "Efficiency", i, f"{v['ctr']}%",
                efficiency_dir
            )
            time.sleep(0.3)

        print(f"\n✅ ダウンロード完了: {base_dir}")


if __name__ == "__main__":
    main()
