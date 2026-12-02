#!/usr/bin/env python3
"""
build.py — static site generator for the blog section of the portfolio.

Usage:
    python build.py

What it does:
    1. Reads every .md file in posts/
    2. Parses YAML-style frontmatter (title, date, tags, description)
    3. Converts markdown body to HTML
    4. Renders each post into templates/post.html  -> output/blog/<slug>.html
    5. Renders the post index into templates/blog.html -> output/blog.html
    6. Copies index.html (the main portfolio page) into output/ untouched

Add a new post:
    Drop a new .md file into posts/ with frontmatter like:

        ---
        title: "My Post Title"
        date: 2026-06-16
        tags: [security, python]
        description: One-sentence summary shown on the listing page.
        ---

        Your markdown content here.

    Then run `python build.py` again. No other files need to change.
"""

import re
import shutil
from datetime import datetime
from pathlib import Path

import markdown as md_lib

ROOT = Path(__file__).parent
POSTS_DIR = ROOT / "posts"
TEMPLATES_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT / "output"
OUTPUT_BLOG_DIR = OUTPUT_DIR / "blog"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)

MD_EXTENSIONS = [
    "fenced_code",
    "codehilite",
    "tables",
    "toc",
    "sane_lists",
]


def slugify(title: str) -> str:
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug).strip("-")
    return slug


def parse_frontmatter(raw_text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(raw_text)
    if not match:
        raise ValueError("Post is missing frontmatter (expected --- block at top).")

    fm_block, body = match.groups()
    meta = {}
    for line in fm_block.splitlines():
        if not line.strip() or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()

        if key == "tags":
            # tags: [a, b, c]
            value = value.strip("[]")
            meta[key] = [t.strip() for t in value.split(",") if t.strip()]
        elif key == "date":
            meta[key] = datetime.strptime(value, "%Y-%m-%d").date()
        else:
            meta[key] = value.strip('"').strip("'")

    return meta, body.strip()


def render_tags_html(tags: list[str]) -> str:
    return "\n    ".join(f'<span class="post-tag">{t}</span>' for t in tags)


def render_tags_inline(tags: list[str]) -> str:
    return "\n      ".join(f'<span class="post-row-tag">{t}</span>' for t in tags)


def load_posts() -> list[dict]:
    posts = []
    for md_file in sorted(POSTS_DIR.glob("*.md")):
        raw = md_file.read_text(encoding="utf-8")
        meta, body_md = parse_frontmatter(raw)

        required = {"title", "date", "description"}
        missing = required - meta.keys()
        if missing:
            raise ValueError(f"{md_file.name} is missing fields: {missing}")

        meta.setdefault("tags", [])
        html_body = md_lib.markdown(body_md, extensions=MD_EXTENSIONS)

        slug = slugify(meta["title"])
        posts.append(
            {
                "slug": slug,
                "title": meta["title"],
                "date": meta["date"],
                "tags": meta["tags"],
                "description": meta["description"],
                "content_html": html_body,
                "source_file": md_file.name,
            }
        )

    # Newest first
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def render_post_page(post: dict, template: str) -> str:
    page = template
    page = page.replace("{{post_title}}", post["title"])
    page = page.replace("{{post_description}}", post["description"])
    page = page.replace("{{post_date}}", post["date"].strftime("%B %-d, %Y"))
    page = page.replace("{{post_tags_html}}", render_tags_html(post["tags"]))
    page = page.replace("{{post_content}}", post["content_html"])
    return page


def render_blog_index(posts: list[dict], template: str) -> str:
    if not posts:
        rows = '<div class="empty-state">no posts yet — check back soon</div>'
    else:
        row_chunks = []
        for post in posts:
            tags_html = render_tags_inline(post["tags"])
            row_chunks.append(
                f"""<a href="/blog/{post['slug']}.html" class="post-row">
      <div class="post-row-top">
        <span class="post-row-title">{post['title']}</span>
        <span class="post-row-date">{post['date'].strftime('%b %-d, %Y')}</span>
      </div>
      <p class="post-row-desc">{post['description']}</p>
      <div class="post-row-tags">
      {tags_html}
      </div>
    </a>"""
            )
        rows = "\n    ".join(row_chunks)

    return template.replace("{{post_list_html}}", rows)


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_BLOG_DIR.mkdir(exist_ok=True)

    post_template = (TEMPLATES_DIR / "post.html").read_text(encoding="utf-8")
    blog_index_template = (TEMPLATES_DIR / "blog.html").read_text(encoding="utf-8")

    posts = load_posts()
    print(f"Found {len(posts)} post(s):")
    for p in posts:
        print(f"  - {p['source_file']}  ->  /blog/{p['slug']}.html")

    # Render individual post pages
    for post in posts:
        page_html = render_post_page(post, post_template)
        out_path = OUTPUT_BLOG_DIR / f"{post['slug']}.html"
        out_path.write_text(page_html, encoding="utf-8")

    # Render blog index
    index_html = render_blog_index(posts, blog_index_template)
    (OUTPUT_DIR / "blog.html").write_text(index_html, encoding="utf-8")

    # Copy main portfolio page through untouched (it's hand-maintained)
    main_page_src = ROOT / "index.html"
    if main_page_src.exists():
        shutil.copy(main_page_src, OUTPUT_DIR / "index.html")

    print(f"\nBuild complete -> {OUTPUT_DIR}/")
    print(f"  {OUTPUT_DIR}/index.html")
    print(f"  {OUTPUT_DIR}/blog.html")
    print(f"  {OUTPUT_DIR}/blog/*.html  ({len(posts)} post page(s))")


if __name__ == "__main__":
    main()
