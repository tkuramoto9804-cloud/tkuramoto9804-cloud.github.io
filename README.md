# mywebsite

プロフィールとブログの個人サイト。Markdown で書いて、`build.py` で HTML に変換します。

## 使い方

```bash
python3 build.py --serve
```

ブラウザで http://localhost:8000 を開きます。内容を書き換えたら、もう一度実行してください（`python3 build.py` だけなら生成のみ）。

## フォルダ構成

| 場所 | 中身 |
|---|---|
| `build.py` | ビルドスクリプト。冒頭の `SITE` でサイト名・説明を設定 |
| `content/about.md` | トップページのプロフィール |
| `posts/*.md` | ブログ記事（`YYYY-MM-DD-slug.md`） |
| `templates/layout.html` | 全ページ共通の枠（ヘッダー・フッター） |
| `static/style.css` | デザイン |
| `site/` | 生成された HTML（自動生成なので直接編集しない） |

## 記事の追加

`posts/` に新しい `.md` を作り、先頭に `title` / `date` / `description` / `tags` を書きます。`draft: true` で下書きになります。

必要なもの: Python 3 と `markdown` パッケージ（なければ `pip install markdown`）。
