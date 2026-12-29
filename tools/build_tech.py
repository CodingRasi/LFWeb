#!/usr/bin/env python3
"""Build Lingofisy Tech from Markdown into static HTML.

The rest of this repository is hand-written HTML with no build step, and that
is deliberate. A blog is the one place where hand-writing does not hold: the
index, the RSS feed and the sitemap all have to stay in sync with every article
or they quietly go stale. So this script owns that sync, and nothing else.

It has no third-party dependencies on purpose. The site deploys from a plain
rsync in .github/workflows/pages.yml, and adding npm to that pipeline to render
a handful of articles would cost more than it returns. The Markdown subset
understood here is documented in SUPPORTED below; it covers what a technical
article needs and deliberately stops there.

    sources   content/tech/*.md   (committed)
    output    tech/               (generated, gitignored, built in CI)

Run it from the repository root:

    python3 tools/build_tech.py
"""

from __future__ import annotations

import html
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SUPPORTED = """
## heading, ### heading, #### heading
paragraphs separated by a blank line
**bold**, *italic*, `inline code`, [link](https://example.com)
- unordered lists
1. ordered lists
> blockquotes
```lang ... ``` fenced code blocks
![alt text](/path/to/image.webp)
--- horizontal rule
"""

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "tech"
OUT = ROOT / "tech"
SITE = "https://lingofisy.com"
SECTION = "Lingofisy Tech"
WORDS_PER_MINUTE = 220

# Bylines are a legal requirement as much as a design one: under section 13
# UrhG an author keeps the right to be named, so every article carries one.
AUTHORS = {
    "rasul": {
        "name": "Rasul Mammadov",
        "role": "Co-Founder",
        "photo": "assets/team/rasul-mammadov.webp",
    },
    "fizza": {
        "name": "Fizza Hagverdizade",
        "role": "Co-Founder & Head of Education",
        "photo": "assets/team/fizza-hagverdizade.webp",
    },
    # For articles neither founder personally shaped. A company byline claims no
    # personal authorship, so nothing is misrepresented when a piece was drafted
    # with AI and reviewed rather than written outright.
    "lingofisy": {
        "name": "Lingofisy",
        "role": "Written by the team",
        "photo": "assets/lingofisy-logo.webp",
    },
}


# ---------- Markdown ----------

INLINE_CODE = re.compile(r"`([^`]+)`")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def inline(text: str) -> str:
    """Render inline Markdown.

    Code spans are lifted out before anything else runs, so an asterisk or a
    bracket inside `code` is never read as formatting.
    """
    spans: list[str] = []

    def stash(m: re.Match[str]) -> str:
        spans.append(html.escape(m.group(1)))
        return f"\x00{len(spans) - 1}\x00"

    text = INLINE_CODE.sub(stash, text)
    text = html.escape(text, quote=False)

    text = IMAGE.sub(r'<img src="\2" alt="\1" loading="lazy" decoding="async">', text)
    text = LINK.sub(_link, text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)

    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{spans[int(m.group(1))]}</code>", text)


def _link(m: re.Match[str]) -> str:
    label, href = m.group(1), m.group(2)
    external = href.startswith("http") and "lingofisy.com" not in href
    rel = ' target="_blank" rel="noopener"' if external else ""
    return f'<a href="{href}"{rel}>{label}</a>'


def slugify(text: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return text.strip("-")


def render(md: str) -> tuple[str, list[tuple[str, str]]]:
    """Return rendered HTML plus the (id, text) of every h2, for the contents."""
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            body: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            code = html.escape("\n".join(body))
            out.append(f"<pre><code{cls}>{code}</code></pre>")
            continue

        if stripped in ("---", "***", "___"):
            out.append("<hr>")
            i += 1
            continue

        heading = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level == 2:
                anchor = slugify(text)
                toc.append((anchor, text))
                out.append(f'<h2 id="{anchor}">{inline(text)}</h2>')
            else:
                out.append(f"<h{level}>{inline(text)}</h{level}>")
            i += 1
            continue

        if stripped.startswith("> "):
            body = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                body.append(lines[i].strip()[2:])
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(body))}</p></blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            body = "".join(f"<li>{inline(x)}</li>" for x in items)
            out.append(f"<ul>{body}</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            body = "".join(f"<li>{inline(x)}</li>" for x in items)
            out.append(f"<ol>{body}</ol>")
            continue

        # A lone image on its own line becomes a figure rather than a paragraph.
        if IMAGE.fullmatch(stripped):
            out.append(f"<figure>{inline(stripped)}</figure>")
            i += 1
            continue

        para = []
        while i < len(lines) and lines[i].strip() and not _breaks_paragraph(lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")

    return "\n".join(out), toc


def _breaks_paragraph(stripped: str) -> bool:
    return (
        stripped.startswith(("```", "> ", "#"))
        or stripped in ("---", "***", "___")
        or bool(re.match(r"^[-*]\s+", stripped))
        or bool(re.match(r"^\d+\.\s+", stripped))
    )


# ---------- articles ----------

def parse(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        sys.exit(f"{path}: missing front matter")

    _, fm, body = raw.split("---", 2)
    meta = {}
    for line in fm.strip().split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()

    for required in ("title", "description", "author", "date"):
        if required not in meta:
            sys.exit(f"{path}: front matter is missing '{required}'")
    if meta["author"] not in AUTHORS:
        sys.exit(f"{path}: unknown author '{meta['author']}' (known: {', '.join(AUTHORS)})")

    try:
        published = datetime.strptime(meta["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        sys.exit(f"{path}: date must be YYYY-MM-DD, got '{meta['date']}'")

    body = body.strip()
    content, toc = render(body)
    words = len(re.findall(r"\w+", re.sub(r"```.*?```", "", body, flags=re.S)))

    return {
        "slug": meta.get("slug") or path.stem,
        "title": meta["title"],
        "description": meta["description"],
        "author": AUTHORS[meta["author"]],
        "date": published,
        "tag": meta.get("tag", "Engineering"),
        "html": content,
        "toc": toc,
        "minutes": max(1, round(words / WORDS_PER_MINUTE)),
    }


# ---------- page chrome ----------

def chrome_head(root: str, title: str, description: str, canonical: str, extra: str = "") -> str:
    t, d = html.escape(title), html.escape(description)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
  <link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Lingofisy">
  <meta property="og:locale" content="en_US">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{SITE}/assets/og-cover.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{t}">
  <meta name="twitter:description" content="{d}">
  <meta name="twitter:image" content="{SITE}/assets/og-cover.png">
  <meta name="description" content="{d}">
  <meta name="theme-color" content="#142150">
  <link rel="alternate" type="application/rss+xml" title="{SECTION}" href="{SITE}/tech/feed.xml">
  <title>{t}</title>
  <link rel="stylesheet" href="{root}styles.css?v=56">{extra}
</head>"""


def chrome_header(root: str) -> str:
    """The one site navigation, identical on every page.

    The brand is the way home, so there is no separate Home item. The first
    three entries are positions inside the homepage's pinned stage: on the
    homepage they seek directly, and from here they carry the seek as a query
    parameter for script.js to apply after the jump.
    """
    return (
        f'<header class="site-header" data-header><div class="container nav-wrap">'
        f'<a class="brand" href="{root}"><img class="brand-image" src="{root}assets/lingofisy-logo.webp" '
        f'width="64" height="64" alt="Lingofisy logo"><span class="wordmark">'
        f'<span class="wordmark-initial">L</span>ingofisy</span></a>'
        f'<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav" '
        f'aria-label="Open menu"><i></i><i></i><i></i></button>'
        f'<nav id="main-nav" aria-label="Main">'
        f'<a href="{root}?seek=0.02&amp;slot=0#story">The coach</a>'
        f'<a href="{root}?seek=0.75&amp;slot=2#story">Learning paths</a>'
        f'<a href="{root}?seek=0.88&amp;slot=4#story">Speaking</a>'
        f'<a href="{root}tech/" aria-current="true">Tech</a>'
        f'<a href="{root}team/">Team</a>'
        f'<a href="{root}affiliate/">Creators</a>'
        f'<a href="{root}#faq">FAQ</a>'
        f'<a class="nav-cta" href="https://tally.so/r/M1RAlE" target="_blank" rel="noopener" '
        f'data-waitlist-open>Join the waitlist <b>&#8594;</b></a></nav></div></header>'
    )


def chrome_footer(root: str) -> str:
    return (
        f'<footer><div class="container footer-bottom">'
        f'<span>&copy; <span data-year>2026</span> Lingofisy. All rights reserved.</span>'
        f'<span class="footer-legal"><a href="{root}legal/imprint.html">Imprint</a>'
        f'<a href="{root}legal/terms.html">Terms</a><a href="{root}legal/privacy.html">Privacy</a>'
        f'<button class="footer-consent" type="button" data-consent-customize>Privacy settings</button>'
        f'<a href="{root}">lingofisy.com</a></span></div></footer>\n'
        f'  <script defer src="{root}script.js?v=27"></script>\n'
        f'{consent(root)}\n</body>\n</html>\n'
    )


def consent(root: str) -> str:
    return (
        '<div class="consent-backdrop" data-consent-backdrop hidden></div>'
        '<section class="consent-banner" data-consent-banner aria-label="Privacy choices" hidden>'
        '<div class="consent-copy"><p class="consent-kicker">Your privacy matters</p><h2>We use cookies</h2>'
        '<p>Lingofisy uses essential storage to keep this website working and remember your privacy choice. '
        'Optional analytics will only be used if you allow them.</p>'
        f'<a href="{root}legal/privacy.html">Read our privacy policy ↗</a></div>'
        '<div class="consent-actions">'
        '<button class="consent-button consent-button-quiet" type="button" data-consent-reject>Reject optional</button>'
        '<button class="consent-button consent-button-ghost" type="button" data-consent-customize>Customize</button>'
        '<button class="consent-button consent-button-primary" type="button" data-consent-accept>Accept all</button>'
        '</div></section>'
        '<section class="consent-modal" data-consent-modal role="dialog" aria-modal="true" '
        'aria-labelledby="consent-title" hidden><div class="consent-modal-head"><div>'
        '<p class="consent-kicker">Privacy settings</p><h2 id="consent-title">Choose what you share</h2></div>'
        '<button class="consent-close" type="button" data-consent-close aria-label="Close privacy settings">'
        '×</button></div><p class="consent-modal-intro">You can change your preferences at any time. '
        'Essential storage is always active because it is needed for the site to work.</p>'
        '<div class="consent-option"><div><strong>Essential</strong><span>Required for basic site '
        'functionality and remembering your choice.</span></div><span class="consent-always">Always on</span></div>'
        '<label class="consent-option consent-option-toggle"><div><strong>Analytics</strong>'
        '<span>Helps us understand which pages are useful. Not currently active on Lingofisy.</span></div>'
        '<input type="checkbox" data-consent-analytics><span class="consent-switch" aria-hidden="true"></span>'
        '</label><div class="consent-modal-actions">'
        '<button class="consent-button consent-button-quiet" type="button" data-consent-reject>Reject optional</button>'
        '<button class="consent-button consent-button-primary" type="button" data-consent-save>Save choices</button>'
        '</div></section>'
    )


def byline(post: dict, root: str) -> str:
    a = post["author"]
    return (
        f'<div class="post-byline"><img src="{root}{a["photo"]}" width="44" height="44" '
        f'loading="lazy" decoding="async" alt="{html.escape(a["name"])}">'
        f'<div><strong>{html.escape(a["name"])}</strong>'
        f'<span>{html.escape(a["role"])}</span></div>'
        f'<p class="post-meta"><time datetime="{post["date"]:%Y-%m-%d}">{fmt(post["date"])}</time>'
        f'<span aria-hidden="true">&middot;</span>{post["minutes"]} min read</p></div>'
    )


def fmt(d: datetime) -> str:
    return f"{d.day} {d:%B %Y}"


# ---------- pages ----------

def build_post(post: dict, others: list[dict]) -> str:
    root = "../../"
    url = f"{SITE}/tech/{post['slug']}/"
    a = post["author"]
    ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"].strftime("%Y-%m-%d"),
        "author": {"@type": "Person", "name": a["name"], "jobTitle": a["role"]},
        "publisher": {"@id": f"{SITE}/#org"},
        "mainEntityOfPage": url,
        "inLanguage": "en",
        "image": f"{SITE}/assets/og-cover.png",
    }
    import json

    extra = f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'

    toc = ""
    if len(post["toc"]) > 2:
        items = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in post["toc"])
        toc = f'<nav class="post-toc" aria-label="On this page"><p>On this page</p><ul>{items}</ul></nav>'

    more = ""
    if others:
        cards = "".join(card(p, root) for p in others[:2])
        more = (
            f'<section class="container tech-more"><h2>Keep <em>reading.</em></h2>'
            f'<div class="tech-grid">{cards}</div></section>'
        )

    return f"""{chrome_head(root, f"{post['title']}, {SECTION}", post['description'], url, extra)}
<body class="legal-page tech-page post-page">
  {chrome_header(root)}
  <main class="legal-main">
    <article class="container post">
      <p class="eyebrow"><span></span><a href="{root}tech/">{SECTION}</a></p>
      <h1>{html.escape(post['title'])}</h1>
      <p class="legal-lead">{html.escape(post['description'])}</p>
      {byline(post, root)}
      {toc}
      <div class="post-body">
{post['html']}
      </div>
      <p class="post-back"><a class="text-link" href="{root}tech/"><b>&#8592;</b> All articles</a></p>
    </article>
    {more}
    <div class="container aff-band">
      <div>
        <p class="eyebrow"><span></span>Before launch</p>
        <h2>Want it on your <em>phone?</em></h2>
        <p class="stage-lead">Lingofisy is not on the stores yet. Join the waitlist and we will email you the day it is, which is the only email you will get unless you ask us for more.</p>
      </div>
      <a class="button primary" href="https://tally.so/r/M1RAlE" target="_blank" rel="noopener" data-waitlist-open>Join the waitlist <b>&#8594;</b></a>
    </div>
  </main>
  {chrome_footer(root)}"""


def card(post: dict, root: str) -> str:
    a = post["author"]
    return (
        f'<a class="tech-card" href="{root}tech/{post["slug"]}/">'
        f'<span class="tech-tag">{html.escape(post["tag"])}</span>'
        f'<h3>{html.escape(post["title"])}</h3>'
        f'<p>{html.escape(post["description"])}</p>'
        f'<span class="tech-card-foot">'
        f'<img src="{root}{a["photo"]}" width="26" height="26" loading="lazy" decoding="async" alt="">'
        f'{html.escape(a["name"])}<b aria-hidden="true">&middot;</b>'
        f'{fmt(post["date"])}<b aria-hidden="true">&middot;</b>{post["minutes"]} min</span></a>'
    )


def build_index(posts: list[dict]) -> str:
    root = "../"
    url = f"{SITE}/tech/"
    description = (
        "How Lingofisy is built. Notes on the web, the app and the AI coach from the two "
        "people building it."
    )
    lead = posts[0] if posts else None
    rest = posts[1:] if posts else []

    featured = ""
    if lead:
        a = lead["author"]
        featured = f"""
    <section class="container tech-featured">
      <a class="tech-lead" href="{root}tech/{lead['slug']}/">
        <span class="tech-tag">{html.escape(lead['tag'])}</span>
        <h2>{html.escape(lead['title'])}</h2>
        <p>{html.escape(lead['description'])}</p>
        <span class="tech-card-foot"><img src="{root}{a['photo']}" width="26" height="26" loading="lazy" decoding="async" alt="">{html.escape(a['name'])}<b aria-hidden="true">&middot;</b>{fmt(lead['date'])}<b aria-hidden="true">&middot;</b>{lead['minutes']} min</span>
      </a>
    </section>"""

    grid = ""
    if rest:
        grid = (
            f'<section class="container tech-list"><h2>More from the <em>team.</em></h2>'
            f'<div class="tech-grid">{"".join(card(p, root) for p in rest)}</div></section>'
        )

    empty = ""
    if not posts:
        empty = (
            '<section class="container tech-list"><p class="legal-lead">'
            'The first articles are being written. Check back shortly.</p></section>'
        )

    return f"""{chrome_head(root, f"{SECTION}, how we build it", description, url)}
<body class="legal-page tech-page">
  {chrome_header(root)}
  <main class="legal-main">
    <section class="container tech-hero">
      <p class="eyebrow"><span></span>{SECTION}</p>
      <h1>How we <em>build it.</em></h1>
      <p class="legal-lead">Notes from inside Lingofisy. The web, the app, the AI coach, and the decisions we had to make twice. Written by the two people doing the work.</p>
      <p class="tech-feed-link"><a class="text-link" href="{root}tech/feed.xml">Subscribe by RSS <b>&#8594;</b></a></p>
    </section>{featured}
    {grid}{empty}
    <div class="container aff-band">
      <div>
        <p class="eyebrow"><span></span>Before launch</p>
        <h2>Want it on your <em>phone?</em></h2>
        <p class="stage-lead">Lingofisy is not on the stores yet. Join the waitlist and we will email you the day it is, which is the only email you will get unless you ask us for more.</p>
      </div>
      <a class="button primary" href="https://tally.so/r/M1RAlE" target="_blank" rel="noopener" data-waitlist-open>Join the waitlist <b>&#8594;</b></a>
    </div>
  </main>
  {chrome_footer(root)}"""


def build_feed(posts: list[dict]) -> str:
    items = []
    for p in posts:
        items.append(
            f"    <item>\n"
            f"      <title>{html.escape(p['title'])}</title>\n"
            f"      <link>{SITE}/tech/{p['slug']}/</link>\n"
            f"      <guid isPermaLink=\"true\">{SITE}/tech/{p['slug']}/</guid>\n"
            f"      <description>{html.escape(p['description'])}</description>\n"
            f"      <author>webmaster@lingofisy.com ({html.escape(p['author']['name'])})</author>\n"
            f"      <pubDate>{p['date']:%a, %d %b %Y} 09:00:00 +0000</pubDate>\n"
            f"    </item>"
        )
    body = "\n".join(items)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{SECTION}</title>
    <link>{SITE}/tech/</link>
    <atom:link href="{SITE}/tech/feed.xml" rel="self" type="application/rss+xml"/>
    <description>How Lingofisy is built. Notes on the web, the app and the AI coach.</description>
    <language>en</language>
{body}
  </channel>
</rss>
"""


def update_sitemap(posts: list[dict]) -> None:
    """Rewrite the block between the tech markers in sitemap.xml."""
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    start, end = "<!-- tech:start -->", "<!-- tech:end -->"
    if start not in text or end not in text:
        print("  sitemap.xml has no tech markers, skipping")
        return

    rows = [
        f'  <url><loc>{SITE}/tech/</loc><lastmod>{posts[0]["date"]:%Y-%m-%d}</lastmod>'
        f"<changefreq>weekly</changefreq><priority>0.7</priority></url>"
    ] if posts else []
    for p in posts:
        rows.append(
            f'  <url><loc>{SITE}/tech/{p["slug"]}/</loc><lastmod>{p["date"]:%Y-%m-%d}</lastmod>'
            f"<changefreq>monthly</changefreq><priority>0.6</priority></url>"
        )

    block = start + "\n" + "\n".join(rows) + "\n  " + end
    path.write_text(
        re.sub(re.escape(start) + r".*?" + re.escape(end), block, text, flags=re.S),
        encoding="utf-8",
    )
    print(f"  sitemap.xml  ({len(rows)} tech URLs)")


def main() -> None:
    if not SRC.exists():
        sys.exit(f"no article directory at {SRC}")

    # The publishing calendar is the date in the front matter. An article dated
    # in the future is written, reviewed and committed, but stays out of the
    # build until its day arrives, so nothing is published that a human has not
    # already signed off. A scheduled run of the deploy workflow is what makes
    # the due ones appear. Pass --drafts to preview everything locally.
    drafts = "--drafts" in sys.argv
    today = datetime.now(timezone.utc).date()

    # A .md file without front matter is a note to ourselves, not an article.
    # STYLE.md lives in here on purpose, where it is hard to ignore.
    sources = [
        p for p in sorted(SRC.glob("*.md"))
        if p.read_text(encoding="utf-8").startswith("---")
    ]

    everything = sorted(
        (parse(p) for p in sources),
        key=lambda p: p["date"],
        reverse=True,
    )
    scheduled = [p for p in everything if p["date"].date() > today]
    posts = everything if drafts else [p for p in everything if p["date"].date() <= today]

    if scheduled:
        word = "included" if drafts else "held back"
        print(f"{len(scheduled)} scheduled article(s) {word}:")
        for p in scheduled:
            print(f"  {p['date']:%a %d %b %Y}  {p['author']['name']:20} {p['slug']}")

    slugs = [p["slug"] for p in posts]
    duplicates = {s for s in slugs if slugs.count(s) > 1}
    if duplicates:
        sys.exit(f"duplicate slugs: {', '.join(sorted(duplicates))}")

    OUT.mkdir(parents=True, exist_ok=True)
    print(f"building {SECTION} -> {OUT.relative_to(ROOT)}/")

    # Renaming or deleting an article used to leave its directory behind, so a
    # withdrawn piece stayed reachable at its old URL and only the index stopped
    # linking to it. Anything in tech/ without a matching article is removed.
    import shutil

    wanted = {p["slug"] for p in posts}
    for stale in OUT.iterdir():
        if stale.is_dir() and stale.name not in wanted:
            shutil.rmtree(stale)
            print(f"  removed stale tech/{stale.name}/")

    for post in posts:
        others = [p for p in posts if p["slug"] != post["slug"]]
        directory = OUT / post["slug"]
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(build_post(post, others), encoding="utf-8")
        print(f"  tech/{post['slug']}/  ({post['minutes']} min, {post['author']['name']})")

    (OUT / "index.html").write_text(build_index(posts), encoding="utf-8")
    (OUT / "feed.xml").write_text(build_feed(posts), encoding="utf-8")
    print(f"  tech/index.html\n  tech/feed.xml")
    update_sitemap(posts)
    print(f"done, {len(posts)} article(s)")


if __name__ == "__main__":
    main()
