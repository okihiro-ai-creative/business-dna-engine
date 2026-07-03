---
name: business-dna-engine
description: YouTube Analytics CSV、WordPress REST API、任意の外部データを統合し、ビジネス分析用DNAファイルを更新する汎用スキル。
---

# Business DNA Engine

## 目的

利用者自身のYouTube Analytics CSV、WordPressサイト、任意の事業データを集約し、`output/_Business_DNA/` 配下に分析用Markdownを生成する。

## 入力

- YouTube Analyticsから利用者が手動でダウンロードしたCSV
- WordPress REST APIの利用者自身の認証情報
- 任意の売上・問い合わせ・SNS指標データ

## 外部サービス依存（BYOK）

- WordPress REST API: 利用者自身のURL、ユーザー名、Application Passwordが必要。
- Google OAuth / YouTube APIs: API取得系スクリプトを使う場合のみ、利用者自身のGoogle Cloud OAuthクライアントが必要。
- Gemini API: Gemini連携を使う場合のみ、利用者自身のAPIキーが必要。

実キー、OAuthトークン、アプリケーションパスワードは配布物に含めない。

## セットアップ

1. `pip install -r requirements.txt` を実行する。
2. WordPressを使う場合は `config/wordpress_sites/example-site.yaml` をコピーし、自分のサイト情報を入れる。
3. Google OAuthを使う場合は `config/google_oauth_client.example.json` をコピーし、`config/google_oauth_client.json` に自分のOAuth情報を入れる。
4. Geminiを使う場合は `config/gemini_api_keys.example.txt` をコピーし、`config/gemini_api_keys.txt` に自分のAPIキーを入れる。
5. 出力先を変える場合は環境変数 `BUSINESS_DNA_ROOT` を設定する。

## 主なコマンド

```powershell
python scripts/generate_channel_dna.py --table "<YouTube Analytics table CSV>" --graph "<optional graph CSV>"
python scripts/generate_performance_report.py --table "<YouTube Analytics table CSV>" --download
python scripts/fetch_wordpress_data.py
python scripts/sync_business_dna.py
```

## 出力

既定では `output/_Business_DNA/` 配下にMarkdownレポート、記事リンク集、サムネイル性能レポートを保存する。

## 禁止

- 実トークン、実APIキー、実パスワードを配布物へ入れない。
- 特定チャンネル名や実績数値をテンプレートへ固定しない。
- 取得した個人情報や売上明細をチャット本文へ貼り付けない。

## 完了条件

- [ ] 入力CSVまたはAPI設定が利用者自身のものになっている。
- [ ] 出力先が `output/_Business_DNA/` または利用者指定先になっている。
- [ ] 実キー・トークン・個人情報をチャットへ出していない。
