#!/usr/bin/env python3
"""個人サイトのビルドスクリプト。

content/ と posts/ の Markdown を HTML に変換して site/ に書き出す。

  python3 build.py           # site/ を生成
  python3 build.py --serve   # 生成して http://localhost:8000 で表示（保存すると自動で再生成）
"""
import hashlib
import html
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from string import Template

import markdown

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
MD_EXTENSIONS = ["extra", "sane_lists", "toc"]

# サイト全体の設定（ここを書き換える）
SITE = {
    "name": "ホーム",
    "description": "研究・学習・日々の記録",
    "lang": "ja",
}


def read_md(path: Path):
    """先頭の --- で囲まれた key: value を meta として読み、本文を HTML にする。"""
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        text = text[m.end():]
    body = markdown.markdown(text, extensions=MD_EXTENSIONS)
    return meta, body


def render(page: str, *, title: str, body: str, root: str, description: str = "") -> str:
    layout = Template((ROOT / "templates" / "layout.html").read_text(encoding="utf-8"))
    full_title = SITE["name"] if title == SITE["name"] else f"{title} | {SITE['name']}"
    return layout.substitute(
        lang=SITE["lang"],
        title=html.escape(full_title),
        description=html.escape(description or SITE["description"]),
        site_name=html.escape(SITE["name"]),
        root=root,
        body=body,
        nav_home="aria-current=\"page\"" if page == "home" else "",
        nav_blog="aria-current=\"page\"" if page == "blog" else "",
        year=date.today().year,
        # CSS の中身が変わると URL も変わり、ブラウザが古い CSS を使い続けない
        css_version=hashlib.md5((ROOT / "static" / "style.css").read_bytes()).hexdigest()[:8],
    )


def load_posts():
    posts = []
    for path in sorted((ROOT / "posts").glob("*.md")):
        meta, body = read_md(path)
        if meta.get("draft", "").lower() == "true":
            continue
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        posts.append({
            "slug": slug,
            "title": meta.get("title", slug),
            "date": meta.get("date", path.stem[:10]),
            "description": meta.get("description", ""),
            "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
            "body": body,
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def post_list(posts, root: str) -> str:
    if not posts:
        return '<p class="muted">まだ記事はありません。</p>'
    items = []
    for p in posts:
        desc = f'<p class="post-desc">{html.escape(p["description"])}</p>' if p["description"] else ""
        items.append(
            f'<li><time datetime="{p["date"]}">{p["date"].replace("-", ".")}</time>'
            f'<div><a href="{root}blog/{p["slug"]}.html">{html.escape(p["title"])}</a>{desc}</div></li>'
        )
    return '<ul class="post-list">' + "".join(items) + "</ul>"


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "blog").mkdir(parents=True)
    shutil.copytree(ROOT / "static", OUT / "static")

    posts = load_posts()

    # トップページ: プロフィール + 最近の記事
    _, about = read_md(ROOT / "content" / "about.md")
    home = (
        f'<section class="profile">{about}</section>'
        f'<section><h2 class="section-title">最近の記事</h2>{post_list(posts[:5], "")}'
        f'<p class="more"><a href="blog/index.html">すべての記事 →</a></p></section>'
    )
    (OUT / "index.html").write_text(
        render("home", title=SITE["name"], body=home, root=""), encoding="utf-8")

    # 記事一覧
    blog = f'<h1>ブログ</h1>{post_list(posts, "../")}'
    (OUT / "blog" / "index.html").write_text(
        render("blog", title="ブログ", body=blog, root="../"), encoding="utf-8")

    # 各記事
    for p in posts:
        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in p["tags"])
        article = (
            f'<article class="post"><header>'
            f'<time datetime="{p["date"]}">{p["date"].replace("-", ".")}</time>'
            f'<h1>{html.escape(p["title"])}</h1>'
            f'{f"<div class=tags>{tags}</div>" if tags else ""}</header>'
            f'{p["body"]}</article>'
            f'<p class="more"><a href="index.html">← 記事一覧へ</a></p>'
        )
        (OUT / "blog" / f'{p["slug"]}.html').write_text(
            render("blog", title=p["title"], body=article, root="../",
                   description=p["description"]), encoding="utf-8")

    print(f"built {len(posts)} post(s) → {OUT}")


WATCHED = ["content", "posts", "templates", "static"]


def snapshot():
    """見張るファイルとその更新時刻の一覧。"""
    files = {ROOT / "build.py"}
    for d in WATCHED:
        files.update(p for p in (ROOT / d).rglob("*") if p.is_file())
    return {p: p.stat().st_mtime for p in files if p.exists()}


def watch():
    """ファイルの保存を見張り、変わったらビルドし直す。"""
    import os
    import time
    before = snapshot()
    while True:
        time.sleep(0.5)
        now = snapshot()
        if now == before:
            continue
        changed = sorted(p.relative_to(ROOT).as_posix()
                         for p in set(now) | set(before) if now.get(p) != before.get(p))
        before = now
        if "build.py" in changed:
            # SITE などの設定を読み直すため、このスクリプトごと起動し直す
            print("build.py が変わったので再起動します")
            os.execv(sys.executable, [sys.executable, *sys.argv])
        print(f"変更: {', '.join(changed)}")
        try:
            build()
        except Exception as e:  # 書きかけのファイルなどで失敗しても見張りは続ける
            print(f"ビルドに失敗しました: {e}")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)  # ログをすぐ表示する
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        import threading
        threading.Thread(target=watch, daemon=True).start()
        class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
            def end_headers(self):
                # 毎回サーバーに確認させ、ブラウザのキャッシュで古い表示が残らないようにする
                self.send_header("Cache-Control", "no-cache")
                super().end_headers()

        handler = functools.partial(NoCacheHandler, directory=str(OUT))
        print("http://localhost:8000 で表示中。保存すると自動でビルドし直します（Ctrl+C で終了）")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
