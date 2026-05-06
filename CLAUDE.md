# Claude API Tutorial App

## 目的
Claude API を体系的に学ぶための教材アプリ。Flask + SQLite + 公式 anthropic SDK
で構築されたシンプルなチャットアプリ。

## 技術スタック
- Python 3.10+, Flask, SQLite (sqlite3 標準ライブラリ)
- フロントエンド: 単一 HTML + 最小 JavaScript (Jinja2 テンプレート)
- Claude SDK: anthropic (公式 Python SDK)

## 設計原則
- 学習目的のため、アーキテクチャは極力シンプルに保つ
- ファイル分割よりも 1 ファイル内の構造の明瞭さを優先
- Claude API のコードに対しては「なぜこう書くか」のコメントを付ける
- セキュリティに関わる箇所（API キー、SQL）は手抜きしない

## ファイル構成
- app.py        # Flask アプリ本体
- db.py         # SQLite 初期化・接続ヘルパー
- templates/    # Jinja2 テンプレート
- static/       # CSS / JS
- chat.db       # SQLite ファイル（gitignore 済み）
- .env          # API キー（gitignore 済み）

## 開発上の禁則
- API キーをコードに直書きしない
- ユーザー入力を SQL に文字列連結しない（必ずプレースホルダ）
- Claude へのリクエストはシステムプロンプトと履歴を毎回送る前提で書く