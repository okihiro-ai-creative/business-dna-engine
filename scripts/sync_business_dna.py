#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

def run_sync():
    script_dir = Path(__file__).parent.resolve()

    # WordPress Sync
    # YouTubeデータはAPIを使わずCSV手動投入のため、ここでは同期しない（SKILL.md参照）。
    print(">>> Syncing WordPress Assets...")
    subprocess.run([sys.executable, str(script_dir / "fetch_wordpress_data.py")], check=True)

    print("\n✅ WordPress component has been synchronized. YouTubeデータはCSVを受け取り次第、別途コマンドを実行してください。")

if __name__ == "__main__":
    run_sync()
