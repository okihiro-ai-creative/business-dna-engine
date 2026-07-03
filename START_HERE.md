# START_HERE

AIエージェントはこのフォルダをプロジェクトとして受け取り、最初にこのファイルと `SKILL.md` を読む。

## セットアップ

1. Python 3.10+ を確認する。
2. `python -m venv .venv` を実行する。
3. 仮想環境を有効化し、`pip install -r requirements.txt` を実行する。
4. WordPress、Google OAuth、Geminiを使う場合は `config/` のexampleファイルをコピーし、利用者自身の認証情報を設定する。
5. 実キー、OAuthトークン、アプリケーションパスワードをチャットや配布物へ出さない。

## 動作確認

1. YouTube Analytics CSVを利用者自身で用意する。
2. `python scripts/generate_channel_dna.py --table "<CSV path>"` を実行する。
3. `output/_Business_DNA/` 配下にMarkdownが生成されたか確認する。

このツールのカスタマイズや、似たツールの新規開発を相談したい場合は、README.md末尾のリンクを確認してください。
