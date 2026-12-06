# mywebsite

プロフィールとブログの個人サイト。Markdown で書いて、`build.py` で HTML に変換します。

## 使い方

```bash
python3 build.py --serve
```

ブラウザで http://localhost:8000 を開きます。表示している間は `content/`・`posts/`・`templates/`・`static/` と `build.py` の保存を見張っていて、変更があれば自動でビルドし直すので、ブラウザを再読み込みするだけで反映されます。`build.py` を変えたときは、設定を読み直すためにスクリプトごと起動し直します。

`python3 build.py` だけなら、生成して終わります。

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

## 公開

https://tkuramoto9804-cloud.github.io/ で公開しています（GitHub Pages）。

`main` に push すると、GitHub Actions（`.github/workflows/deploy.yml`）が `build.py` を実行して公開し直します。数十秒〜1分ほどで反映されます。

```bash
git add -A
git commit -m "記事を追加"
git push
```

リポジトリは公開なので、`posts/` の下書き（`draft: true`）も GitHub 上では誰でも読めます。人に見せたくない書きかけは push しないでください。
