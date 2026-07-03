#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

def run_sync():
    script_dir = Path(__file__).parent.resolve()
    
    # 1. YouTube Sync
    print(">>> Syncing YouTube Data...")
    subprocess.run([sys.executable, str(script_dir / "fetch_youtube_stats.py")], check=True)
    
    # 2. WordPress Sync
    print("\n>>> Syncing WordPress Assets...")
    subprocess.run([sys.executable, str(script_dir / "fetch_wordpress_data.py")], check=True)
    
    print("\n✅ All Business DNA components have been synchronized.")

if __name__ == "__main__":
    run_sync()
