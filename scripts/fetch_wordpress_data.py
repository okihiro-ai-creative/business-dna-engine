import requests
from requests.auth import HTTPBasicAuth
import yaml
import os
from pathlib import Path

SKILL_ROOT = Path(__file__).parent.parent.resolve()
WP_CONFIG_DIR = Path(os.environ.get("WORDPRESS_CONFIG_DIR", SKILL_ROOT / "config" / "wordpress_sites"))

def fetch_latest_posts(config_file):
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    site_url = config.get('site_url').rstrip('/')
    username = config.get('username')
    app_password = config.get('app_password')
    
    # WordPress REST API endpoint
    api_url = f"{site_url}/wp-json/wp/v2/posts"
    params = {
        'per_page': 10,
        'status': 'publish',
        '_fields': 'id,date,title,slug,excerpt'
    }
    
    print(f"  > Fetching from {site_url}...")
    try:
        response = requests.get(
            api_url,
            params=params,
            auth=HTTPBasicAuth(username, app_password),
            timeout=10
        )
        response.raise_for_status()
        posts = response.json()
        return posts
    except Exception as e:
        print(f"  ❌ Error fetching from {site_url}: {e}")
        return []

def run_wp_fetch():
    print("--- WordPress Live Data Fetching ---")
    
    dna_root = Path(os.environ.get("BUSINESS_DNA_ROOT", SKILL_ROOT / "output" / "_Business_DNA"))
    output_path = dna_root / "03_Assets" / "Article_Links.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Important sites from YAML files
    config_files = list(WP_CONFIG_DIR.glob("*.yaml"))
    
    with open(output_path, 'w', encoding='utf-8') as out:
        out.write("# 記事・LPリンク集 (Article & LP Assets)\n\n")
        out.write("> [!NOTE] This file is automatically updated via WordPress REST API.\n\n")
        
        for config_path in config_files:
            site_name = config_path.stem
            print(f"Processing {site_name}...")
            posts = fetch_latest_posts(config_path)
            
            out.write(f"### {site_name} ({len(posts)} latest posts)\n\n")
            for p in posts:
                title = p['title']['rendered']
                date = p['date'].split('T')[0]
                slug = p['slug']
                # Strip HTML from excerpt
                excerpt = p['excerpt']['rendered'].replace('<p>', '').replace('</p>', '').strip()
                out.write(f"- **{title}** ({date})  \n  `{slug}` - {excerpt}\n\n")

    print(f"✅ WordPress asset sync complete: {output_path}")

if __name__ == "__main__":
    run_wp_fetch()
