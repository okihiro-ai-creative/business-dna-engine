#!/usr/bin/env python3
"""
generate_channel_dna.py (CSV Analytics Edition)

YouTube APIの代わりに、YouTubeアナリティクスからダウンロードしたCSVを読み込み、
YouTube_Channel_RawData.md を生成するスクリプト。

【実行例】
  python scripts/generate_channel_dna.py --table "<downloads folder>\\表データ.csv" --graph "<downloads folder>\\グラフデータ.csv"
  python scripts/generate_channel_dna.py --table "<downloads folder>\\表データ.csv"  # グラフデータは省略可

【出力】
  <business dna output folder>\\YouTube_Channel_RawData.md
"""

import sys
import csv
import argparse
import os
from pathlib import Path
from datetime import datetime
from collections import defaultdict

OUTPUT_FILE = Path(os.environ.get("BUSINESS_DNA_ROOT", Path(__file__).parent.parent / "output" / "_Business_DNA")) / "02_Channels" / "YouTube_Metrics" / "YouTube_Channel_RawData.md"

SHORT_THRESHOLD_SECONDS = 120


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


def load_table_data(filepath):
    videos = {}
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
            videos[video_id] = {
                "title": title,
                "published_at": row.get("動画公開時刻", "").strip(),
                "duration_sec": duration_sec,
                "engage_views": row.get("エンゲージ ビュー", "0") or "0",
                "avg_view_rate": row.get("平均視聴率 (%)", "") or "",
                "unique_viewers": row.get("ユニーク視聴者数", "") or "",
                "new_viewers": row.get("新しい視聴者数", "") or "",
                "repeat_viewers": row.get("リピーター", "") or "",
                "impressions": row.get("インプレッション数", "") or "",
                "ctr": row.get("インプレッションのクリック率 (%)", "") or "",
                "avg_view_duration": row.get("平均視聴時間", "") or "",
                "total_watch_hours": row.get("総再生時間（単位: 時間）", "") or "",
                "subscribers_gained": row.get("チャンネル登録者", "") or "",
                "estimated_revenue_jpy": row.get("推定収益 (JPY)", "") or "",
            }
    return videos


def load_graph_data(filepath):
    daily_data = defaultdict(list)
    with open(filepath, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            video_id = row.get("コンテンツ", "").strip()
            date = row.get("日付", "").strip()
            views = row.get("エンゲージ ビュー", "0") or "0"
            if video_id and date:
                try:
                    daily_data[video_id].append((date, int(views)))
                except ValueError:
                    pass
    return daily_data


def format_duration(seconds):
    if not seconds:
        return "不明"
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def build_peak_info(daily_list):
    if not daily_list:
        return None, None, None
    sorted_data = sorted(daily_list, key=lambda x: x[1], reverse=True)
    peak_date, peak_views = sorted_data[0]
    first_3 = sorted(daily_list, key=lambda x: x[0])[:3]
    first_3_total = sum(v for _, v in first_3)
    return peak_date, peak_views, first_3_total


def main():
    parser = argparse.ArgumentParser(description="YouTubeアナリティクスCSVからChannel RawDataを生成する")
    parser.add_argument("--table", required=True, help="表データCSVのパス（例: <downloads folder>\\表データ.csv）")
    parser.add_argument("--graph", required=False, default=None, help="グラフデータCSVのパス（省略可）")
    args = parser.parse_args()

    table_csv = Path(args.table)
    graph_csv = Path(args.graph) if args.graph else None

    print("【YouTube Channel DNA 生成 (CSV Analytics Edition)】")
    print(f"  > 表データ: {table_csv}")
    print(f"  > グラフデータ: {graph_csv or '（省略）'}")

    if not table_csv.exists():
        print(f"\n❌ 表データCSVが見つかりません: {table_csv}")
        sys.exit(1)

    print("\n  > 表データを読み込み中...")
    videos = load_table_data(table_csv)
    print(f"  > {len(videos)} 件の長尺動画を検出（ショート除外済み）")

    graph = {}
    if graph_csv:
        if not graph_csv.exists():
            print(f"  ⚠️ グラフデータが見つかりません（スキップ）: {graph_csv}")
        else:
            print("  > グラフデータを読み込み中...")
            graph = load_graph_data(graph_csv)

    sorted_videos = sorted(
        videos.items(),
        key=lambda x: int(x[1]["engage_views"].replace(",", "") or 0),
        reverse=True
    )

    output = "# チャンネルDNA原材料 (長尺専用 / チャンネル: 利用者チャンネル)\n"
    output += f"抽出日: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    output += "データソース: YouTubeアナリティクス CSVエクスポート（ショート除外済み）\n\n"
    output += "---\n\n"

    for video_id, v in sorted_videos:
        daily = graph.get(video_id, [])
        peak_date, peak_views, first_3_total = build_peak_info(daily)

        output += f"## {v['title']}\n"
        output += f"- **動画ID**: {video_id} (https://youtu.be/{video_id})\n"
        output += f"- **公開日**: {v['published_at']}\n"
        output += f"- **長さ**: {format_duration(v['duration_sec'])}\n"
        output += f"- **エンゲージビュー**: {v['engage_views']}\n"
        output += f"- **平均視聴率**: {v['avg_view_rate']}%\n"
        output += f"- **平均視聴時間**: {v['avg_view_duration']}\n"
        output += f"- **ユニーク視聴者**: {v['unique_viewers']}\n"
        output += f"  - 新規: {v['new_viewers']} / リピーター: {v['repeat_viewers']}\n"
        output += f"- **インプレッション**: {v['impressions']} (CTR: {v['ctr']}%)\n"
        output += f"- **総再生時間**: {v['total_watch_hours']} 時間\n"
        output += f"- **登録者獲得数**: {v['subscribers_gained']}\n"
        output += f"- **推定収益**: {v['estimated_revenue_jpy']} JPY\n"
        if peak_date:
            output += f"- **ピーク日**: {peak_date} ({peak_views} views)\n"
        if first_3_total is not None:
            output += f"- **初動3日合計**: {first_3_total} views\n"
        output += "\n"

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(output)

    print(f"\n✅ 生データの抽出完了: {OUTPUT_FILE}")
    print(f"   -> {len(sorted_videos)} 件の動画データを出力しました。")
    print("   -> 以降の分析・プロファイリングはエージェントAI（Antigravity）が実行します。")


if __name__ == "__main__":
    main()
