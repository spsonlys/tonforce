#!/usr/bin/env python3
"""
TonForce Blog Builder
─────────────────────
Reads Markdown posts from blog/posts/, en/blog/posts/, ua/blog/posts/
Generates HTML pages, blog index pages, RSS feeds, and updated sitemap.

Frontmatter format (set by Decap CMS):
---
title: "Post Title"
lead: "Short summary"
date: 2026-05-28T00:00:00.000+03:00
category: "announcements"
cover_emoji: "🚀"
cover_image: "/images/blog/cover.png"  # optional
read_time: 5
meta_description: "SEO description"
published: true
---
"""

import json
import os
import re
import shutil
import sys
import subprocess
from datetime import date, datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape


def parse_frontmatter(text):
    """Parse YAML frontmatter at the start of a Markdown file.

    Returns (metadata_dict, body_text). If no frontmatter, returns ({}, text).
    """
    if not text.startswith("---"):
        return {}, text
    # Find closing ---
    parts = text.split("\n---", 1)
    if len(parts) < 2:
        return {}, text
    # parts[0] starts with "---\n..."
    yaml_block = parts[0][3:].lstrip("\n")
    body = parts[1].lstrip("\n")
    metadata = yaml.safe_load(yaml_block) or {}
    if not isinstance(metadata, dict):
        raise ValueError("Post frontmatter must be a mapping")
    return metadata, body

# ─── Configuration ─────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
TEMPLATES_DIR = Path(__file__).parent / "templates"
LEGACY_CONFIG = Path(__file__).parent / "legacy_posts.json"

SITE_URL = "https://tonforce.app"

LANGUAGES = {
    "ru": {"path": "blog", "html_lang": "ru", "og_locale": "ru_RU"},
    "en": {"path": "en/blog", "html_lang": "en", "og_locale": "en_US"},
    "ua": {"path": "ua/blog", "html_lang": "uk", "og_locale": "uk_UA"},
}

# i18n labels — translated UI strings per language
I18N = {
    "ru": {
        "blog_title": "Блог TonForce",
        "blog_subtitle": "Новости, обновления и аналитика платформы",
        "back_to_blog": "← Назад к блогу",
        "share_label": "Поделиться статьёй",
        "share_copy": "🔗 Скопировать ссылку",
        "share_copied": "✓ Скопировано",
        "comments_title": "💬 Комментарии",
        "comments_consent": "Комментарии предоставляет Disqus. При загрузке сервис может использовать cookies и обрабатывать данные о вашем устройстве и посещении, в том числе для рекламы. Выбор действует только на этой странице.",
        "comments_privacy": "Политика конфиденциальности Disqus",
        "comments_allow": "Разрешить комментарии",
        "comments_decline": "Отказаться",
        "comments_declined": "Комментарии не загружены. Вы можете изменить выбор.",
        "comments_revoke": "Отключить комментарии",
        "comments_error": "Не удалось загрузить комментарии. Попробуйте ещё раз.",
        "comments_noscript": "Для загрузки комментариев Disqus нужен JavaScript.",
        "related_posts": "Похожие статьи",
        "read_more": "Читать дальше",
        "launch_btn": "Открыть в Telegram",
        "min_label": "мин",
        "nav_about": "О проекте",
        "nav_security": "Безопасность",
        "nav_levels": "Уровни",
        "nav_blog": "Блог",
        "footer_about": "О проекте",
        "footer_security": "Безопасность",
        "footer_blog": "Блог",
        "footer_brand": "TonForce",
        "footer_copy": "© 2027 TonForce. Децентрализованная матрица в блокчейне TON.",
        "no_posts": "Скоро здесь появятся статьи.",
        "rss_description": "Новости и обновления децентрализованной матричной платформы TonForce",
        "categories": {
            "announcements": "Анонс",
            "guides": "Гайд",
            "security": "Безопасность",
            "case-studies": "Кейсы",
            "analytics": "Аналитика",
            "success-stories": "Истории успеха",
        },
        "months": ["января", "февраля", "марта", "апреля", "мая", "июня",
                   "июля", "августа", "сентября", "октября", "ноября", "декабря"],
    },
    "en": {
        "blog_title": "TonForce Blog",
        "blog_subtitle": "News, updates and platform analytics",
        "back_to_blog": "← Back to blog",
        "share_label": "Share article",
        "share_copy": "🔗 Copy link",
        "share_copied": "✓ Copied",
        "comments_title": "💬 Comments",
        "comments_consent": "Comments are provided by Disqus. Loading them may allow Disqus to use cookies and process device and browsing data, including for advertising. Your choice applies to this page only.",
        "comments_privacy": "Disqus privacy policy",
        "comments_allow": "Allow comments",
        "comments_decline": "Decline",
        "comments_declined": "Comments are not loaded. You can change your choice.",
        "comments_revoke": "Disable comments",
        "comments_error": "Comments could not be loaded. Please try again.",
        "comments_noscript": "JavaScript is required to load Disqus comments.",
        "related_posts": "Related posts",
        "read_more": "Read more",
        "launch_btn": "Open in Telegram",
        "min_label": "min",
        "nav_about": "About",
        "nav_security": "Security",
        "nav_levels": "Levels",
        "nav_blog": "Blog",
        "footer_about": "About",
        "footer_security": "Security",
        "footer_blog": "Blog",
        "footer_brand": "TonForce",
        "footer_copy": "© 2027 TonForce. Decentralized matrix on the TON blockchain.",
        "no_posts": "Posts will appear here soon.",
        "rss_description": "News and updates from the TonForce decentralized matrix platform",
        "categories": {
            "announcements": "Announcement",
            "guides": "Guide",
            "security": "Security",
            "case-studies": "Case studies",
            "analytics": "Analytics",
            "success-stories": "Success stories",
        },
        "months": ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"],
    },
    "ua": {
        "blog_title": "Блог TonForce",
        "blog_subtitle": "Новини, оновлення та аналітика платформи",
        "back_to_blog": "← Назад до блогу",
        "share_label": "Поділитися статтею",
        "share_copy": "🔗 Копіювати посилання",
        "share_copied": "✓ Скопійовано",
        "comments_title": "💬 Коментарі",
        "comments_consent": "Коментарі надає Disqus. Під час завантаження сервіс може використовувати cookies та обробляти дані про ваш пристрій і відвідування, зокрема для реклами. Вибір діє лише на цій сторінці.",
        "comments_privacy": "Політика конфіденційності Disqus",
        "comments_allow": "Дозволити коментарі",
        "comments_decline": "Відмовитися",
        "comments_declined": "Коментарі не завантажено. Ви можете змінити вибір.",
        "comments_revoke": "Вимкнути коментарі",
        "comments_error": "Не вдалося завантажити коментарі. Спробуйте ще раз.",
        "comments_noscript": "Для завантаження коментарів Disqus потрібен JavaScript.",
        "related_posts": "Схожі статті",
        "read_more": "Читати далі",
        "launch_btn": "Відкрити в Telegram",
        "min_label": "хв",
        "nav_about": "Про проєкт",
        "nav_security": "Безпека",
        "nav_levels": "Рівні",
        "nav_blog": "Блог",
        "footer_about": "Про проєкт",
        "footer_security": "Безпека",
        "footer_blog": "Блог",
        "footer_brand": "TonForce",
        "footer_copy": "© 2027 TonForce. Децентралізована матриця в блокчейні TON.",
        "no_posts": "Незабаром тут з'являться статті.",
        "rss_description": "Новини та оновлення децентралізованої матричної платформи TonForce",
        "categories": {
            "announcements": "Анонс",
            "guides": "Гайд",
            "security": "Безпека",
            "case-studies": "Кейси",
            "analytics": "Аналітика",
            "success-stories": "Історії успіху",
        },
        "months": ["січня", "лютого", "березня", "квітня", "травня", "червня",
                   "липня", "серпня", "вересня", "жовтня", "листопада", "грудня"],
    },
}


# ─── Helpers ───────────────────────────────────────────────────────

def format_date(date_obj, lang):
    """Format datetime as '25 мая 2026' / '25 May 2026' / '25 травня 2026'."""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.fromisoformat(date_obj.replace("Z", "+00:00"))
        except ValueError:
            return date_obj
    return f"{date_obj.day} {I18N[lang]['months'][date_obj.month - 1]} {date_obj.year}"


def iso_date(date_obj):
    """Return ISO 8601 string for datetime field in schema/OG."""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.fromisoformat(date_obj.replace("Z", "+00:00"))
        except ValueError:
            return date_obj
    return parse_date(date_obj).strftime("%Y-%m-%dT%H:%M:%SZ")


def rss_date(date_obj):
    """RFC 822 date for RSS."""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.fromisoformat(date_obj.replace("Z", "+00:00"))
        except ValueError:
            return date_obj
    return parse_date(date_obj).strftime("%a, %d %b %Y %H:%M:%S +0000")


def parse_date(value):
    """Return datetime from various input forms."""
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    elif isinstance(value, date) and not isinstance(value, datetime):
        value = datetime(value.year, value.month, value.day)
    if not isinstance(value, datetime):
        raise ValueError("Post date must be a valid ISO date")
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def share_text(title, lang):
    """URL-encoded share text."""
    return quote(title)


# ─── Load posts ────────────────────────────────────────────────────

def load_posts_for_lang(lang_code):
    """Load all .md posts for a language (Markdown + legacy) and sort by date desc."""
    lang_cfg = LANGUAGES[lang_code]
    posts_dir = ROOT / lang_cfg["path"] / "posts"
    posts = []

    # 1. Markdown posts (from Decap CMS)
    if posts_dir.exists():
        for md_file in posts_dir.glob("*.md"):
            try:
                text = md_file.read_text(encoding="utf-8")
                meta, body = parse_frontmatter(text)
                if meta.get("published") is False:
                    continue
                if not meta.get("title") or "date" not in meta:
                    raise ValueError("Published posts need title and date")
                slug = md_file.stem
                # Convert Markdown body → HTML
                html_body = markdown.markdown(
                    body,
                    extensions=["extra", "tables", "nl2br", "sane_lists"],
                )
                posts.append({
                    "slug": slug,
                    "title": meta.get("title", "Untitled"),
                    "lead": meta.get("lead", ""),
                    "date": parse_date(meta["date"]),
                    "category": meta.get("category", "announcements"),
                    "cover_emoji": meta.get("cover_emoji", "📝"),
                    "cover_image": meta.get("cover_image"),
                    "read_time": meta.get("read_time", 5),
                    "meta_description": meta.get("meta_description", meta.get("lead", "")),
                    "body_html": html_body,
                    "is_legacy": False,
                })
            except Exception as e:
                raise ValueError(f"Error parsing {md_file}: {e}") from e

    # 2. Legacy posts (existing HTML files, metadata from JSON)
    if LEGACY_CONFIG.exists():
        with open(LEGACY_CONFIG, "r", encoding="utf-8") as f:
            legacy_data = json.load(f)
        for post in legacy_data.get(lang_code, []):
            post["date"] = parse_date(post["date"])
            post["is_legacy"] = True
            post["meta_description"] = post.get("meta_description", post.get("lead", ""))
            posts.append(post)

    # Sort by date desc
    posts.sort(key=lambda p: p["date"], reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)):
        raise ValueError(f"Duplicate published slug in {lang_code}")
    return posts


# ─── Render ────────────────────────────────────────────────────────

def post_url_for(lang_code, slug):
    """Canonical URL with UTF-8 path segment encoded."""
    return f"{SITE_URL}/{LANGUAGES[lang_code]['path']}/{quote(slug, safe='')}.html"


def render_post(env, post, lang_code, all_posts, all_posts_by_lang):
    """Render single post HTML."""
    lang_cfg = LANGUAGES[lang_code]
    labels = I18N[lang_code]
    tpl = env.get_template("post.html.j2")

    # Related: 2 newest posts excluding this one
    related = [p for p in all_posts if p["slug"] != post["slug"]][:2]

    blog_base = f"/{lang_cfg['path']}/"
    post_url = post_url_for(lang_code, post["slug"])

    # Only real, published versions of this slug; use the language's canonical code.
    alt_links = {
        LANGUAGES[code]["html_lang"]: post_url_for(code, post["slug"])
        for code, available in all_posts_by_lang.items()
        if any(other["slug"] == post["slug"] for other in available)
    }

    return tpl.render(
        post=post,
        lang=lang_code,
        lang_cfg=lang_cfg,
        labels=labels,
        related=related,
        site_url=SITE_URL,
        blog_base=blog_base,
        post_url=post_url,
        alt_links=alt_links,
        category_label=labels["categories"].get(post["category"], post["category"]),
        formatted_date=format_date(post["date"], lang_code),
        iso_published=iso_date(post["date"]),
        share_text_encoded=share_text(post["title"], lang_code),
    )


def render_index(env, posts, lang_code):
    """Render blog index page."""
    lang_cfg = LANGUAGES[lang_code]
    labels = I18N[lang_code]
    tpl = env.get_template("blog_index.html.j2")
    blog_base = f"/{lang_cfg['path']}/"

    rendered_posts = []
    for p in posts:
        rendered_posts.append({
            **p,
            "category_label": labels["categories"].get(p["category"], p["category"]),
            "formatted_date": format_date(p["date"], lang_code),
        })

    return tpl.render(
        posts=rendered_posts,
        lang=lang_code,
        lang_cfg=lang_cfg,
        labels=labels,
        site_url=SITE_URL,
        blog_base=blog_base,
    )


def render_rss(env, posts, lang_code):
    """Render RSS feed."""
    lang_cfg = LANGUAGES[lang_code]
    labels = I18N[lang_code]
    tpl = env.get_template("rss.xml.j2")
    blog_base = f"/{lang_cfg['path']}/"

    rss_posts = []
    for p in posts[:20]:  # last 20
        rss_posts.append({
            **p,
            "url": post_url_for(lang_code, p["slug"]),
            "rss_date": rss_date(p["date"]),
        })

    return tpl.render(
        posts=rss_posts,
        lang=lang_code,
        lang_cfg=lang_cfg,
        labels=labels,
        site_url=SITE_URL,
        blog_base=blog_base,
        build_date=datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000"),
    )


# ─── Sitemap ───────────────────────────────────────────────────────

def git_lastmod(path):
    """Use the actual committed change date; omit lastmod when history is unavailable."""
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", path],
            cwd=ROOT, text=True, stderr=subprocess.DEVNULL,
        ).strip()
        return out if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out) else None
    except (OSError, subprocess.SubprocessError):
        return None


def build_sitemap(all_posts_by_lang):
    """Generate a canonical, XML-safe sitemap with real modification dates."""
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']

    def add_url(url, modified=None):
        lines.extend(["  <url>", f"    <loc>{escape(url)}</loc>"])
        if modified:
            lines.append(f"    <lastmod>{modified}</lastmod>")
        lines.append("  </url>")

    for path, filename in [("/", "index.html"), ("/en/", "en/index.html"), ("/ua/", "ua/index.html")]:
        # Homepage CSS and scripts are included because they change the rendered page.
        candidates = [git_lastmod(filename), git_lastmod("assets/tonforce-hero.css"), git_lastmod("assets/tonforce-levels.js")]
        add_url(f"{SITE_URL}{path}", max(filter(None, candidates), default=None))

    for lang_code, posts in all_posts_by_lang.items():
        blog_base = f"/{LANGUAGES[lang_code]['path']}/"
        latest = max((parse_date(p["date"]).date().isoformat() for p in posts), default=None)
        add_url(f"{SITE_URL}{blog_base}", latest)
        for post in posts:
            add_url(post_url_for(lang_code, post["slug"]), parse_date(post["date"]).date().isoformat())

    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


# ─── Main ──────────────────────────────────────────────────────────

def main():
    print("🔨 TonForce Blog Builder")
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml", "html.j2", "xml.j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    # Load all languages before rendering so hreflang is reciprocal and correct.
    all_posts_by_lang = {code: load_posts_for_lang(code) for code in LANGUAGES}

    for lang_code in LANGUAGES.keys():
        lang_cfg = LANGUAGES[lang_code]
        out_dir = ROOT / lang_cfg["path"]
        out_dir.mkdir(parents=True, exist_ok=True)

        posts = all_posts_by_lang[lang_code]
        print(f"\n  [{lang_code.upper()}] Found {len(posts)} posts")

        # Render each non-legacy post
        for post in posts:
            if post["is_legacy"]:
                continue
            out_file = out_dir / f"{post['slug']}.html"
            html = render_post(env, post, lang_code, posts, all_posts_by_lang)
            out_file.write_text(html, encoding="utf-8")
            print(f"    ✓ {out_file.relative_to(ROOT)}")

        # Render blog index
        index_html = render_index(env, posts, lang_code)
        (out_dir / "index.html").write_text(index_html, encoding="utf-8")
        print(f"    ✓ {(out_dir / 'index.html').relative_to(ROOT)}")

        # Render RSS
        rss_xml = render_rss(env, posts, lang_code)
        (out_dir / "rss.xml").write_text(rss_xml, encoding="utf-8")
        print(f"    ✓ {(out_dir / 'rss.xml').relative_to(ROOT)}")

    # Build sitemap
    sitemap = build_sitemap(all_posts_by_lang)
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"\n  ✓ sitemap.xml updated")

    print("\n✅ Done!")


if __name__ == "__main__":
    main()
