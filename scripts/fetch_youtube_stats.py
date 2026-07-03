#!/usr/bin/env python3
import sys
import os
import argparse
from pathlib import Path

# Add lib to path
SKILL_ROOT = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(SKILL_ROOT / "lib"))

from lib_youtube_auth import get_authenticated_service

def get_stats(profile_name="default"):
    print(f"--- YouTube Stats for {profile_name} ---")
    youtube = get_authenticated_service(profile_name=profile_name)
    if not youtube:
        print("❌ 認証に失敗しました。")
        return

    # チャンネル情報の取得
    ch_resp = youtube.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()
    if not ch_resp["items"]:
        print("❌ チャンネル情報が見つかりません。")
        return

    channel = ch_resp["items"][0]
    stats = channel["statistics"]
    title = channel['snippet']['title']
    
    # データを整形して保存
    dna_root = Path(os.environ.get("BUSINESS_DNA_ROOT", SKILL_ROOT / "output" / "_Business_DNA"))
    output_file = dna_root / "04_Metrics" / "YouTube_Status.md"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(f"# YouTube チャンネル状況: {title}\n\n")
        f.write(f"## 全体統計\n")
        f.write(f"- **登録者数**: {stats.get('subscriberCount', 'N/A')}\n")
        f.write(f"- **総再生回数**: {stats.get('viewCount', 'N/A')}\n")
        f.write(f"- **総動画数**: {stats.get('videoCount', 'N/A')}\n\n")

        # 最近の動画10件
        uploads_id = channel["contentDetails"]["relatedPlaylists"]["uploads"]
        playlist_items = youtube.playlistItems().list(part="snippet", playlistId=uploads_id, maxResults=10).execute()
        
        f.write("## 最新の投稿 (Top 10)\n\n")
        video_ids = [item["snippet"]["resourceId"]["videoId"] for item in playlist_items["items"]]
        
        if video_ids:
            v_resp = youtube.videos().list(part="snippet,statistics", id=",".join(video_ids)).execute()
            for v in v_resp["items"]:
                v_stats = v["statistics"]
                v_title = v["snippet"]["title"]
                views = v_stats.get("viewCount", "0")
                likes = v_stats.get("likeCount", "0")
                comments = v_stats.get("commentCount", "0")
                v_id = v['id']
                f.write(f"### {v_title}\n")
                f.write(f"- URL: https://youtu.be/{v_id}\n")
                f.write(f"- 再生数: {views} | 高評価: {likes} | コメント: {comments}\n\n")

    print(f"✅ YouTube stats updated: {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default="default", help="YouTube profile name")
    args = parser.parse_args()
    get_stats(args.profile)
