#!/usr/bin/env python3
"""Build the site into the repository root, where GitHub Pages serves it.

    pip install -r requirements.txt
    python build.py                 build every page, the feed and the sitemap
    python build.py new "My title"  start a post in content/posts/
    python build.py --check         fail if the committed pages are out of date

Pages live in src/pages, posts in content/posts, and shared details (topics,
project status, links) in src/site.toml. See README.md.
"""

import hashlib
import re
import sys
import tomllib
from datetime import date, datetime, time, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = Path(__file__).resolve().parent
POSTS = ROOT / "content/posts"
PHOTO = "assets/img/kenneth.jpg"
HOME_PHOTO = "assets/img/kenneth-home.jpg"
WORDS_PER_MINUTE = 220
POST_FIELDS = {"title", "topic", "summary", "external", "draft"}


def day(value):
    return f"{value.day} {value:%b %Y}"


def scrollable(html):
    """Let keyboard users focus code blocks, so long lines can be scrolled."""
    return Markup(html.replace("<pre>", '<pre tabindex="0">'))


def code(source, language):
    formatter = HtmlFormatter(cssclass="code", wrapcode=True)
    return scrollable(highlight(source.strip("\n"), get_lexer_by_name(language), formatter))


def asset(path):
    """Add a fingerprint, so browsers never pair a new page with an old file."""
    return f"{path}?v={hashlib.sha256((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:8]}"


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_post(path, topics):
    """A post is a Markdown file named YYYY-MM-DD-slug.md with a short header."""
    name = re.fullmatch(r"(\d{4}-\d\d-\d\d)-(.+)", path.stem)
    if not name:
        raise SystemExit(f"{path.name}: name posts YYYY-MM-DD-some-title.md")
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise SystemExit(f"{path.name}: start with a header between two --- lines")
    post = {}
    for line in filter(str.strip, parts[1].splitlines()):
        key, _, value = line.partition(":")
        post[key.strip()] = value.strip()
    if unknown := post.keys() - POST_FIELDS:
        raise SystemExit(f"{path.name}: unknown header field {', '.join(sorted(unknown))}")
    if post.get("draft", "").lower() in {"true", "yes"}:
        return None  # drafts can be half finished, so skip the checks below
    if not post.get("title") or post.get("topic") not in topics:
        raise SystemExit(f"{path.name}: needs a title, and a topic from: {', '.join(topics)}")

    body = parts[2].strip()
    md = markdown.Markdown(
        extensions=["fenced_code", "codehilite", "tables", "footnotes", "toc", "sane_lists", "smarty"],
        extension_configs={
            "codehilite": {"css_class": "code", "guess_lang": False},
            "toc": {"permalink": False},
        },
    )
    external = post.get("external")
    slug = name[2]
    return {
        "title": post["title"],
        "topic": topics[post["topic"]],
        "summary": post.get("summary", ""),
        "external": external,
        "date": date.fromisoformat(name[1]),
        "slug": slug,
        "url": external or f"/writing/{slug}.html",
        "html": scrollable(md.convert(body)),
        "minutes": max(1, round(len(body.split()) / WORDS_PER_MINUTE)),
    }


def load_posts(topics):
    posts = filter(None, (read_post(p, topics) for p in POSTS.glob("*.md")))
    return sorted(posts, key=lambda p: (p["date"], p["slug"]), reverse=True)


def render():
    """Return every generated file as {path relative to the root: text}."""
    config = tomllib.loads((ROOT / "src/site.toml").read_text(encoding="utf-8"))
    topics = {t["id"]: t for t in config["topics"]}
    posts = load_posts(topics)

    env = Environment(
        loader=FileSystemLoader(ROOT / "src"),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
        undefined=StrictUndefined,
    )
    env.filters["asset"] = asset
    env.filters["day"] = day
    env.filters["code"] = lambda source, language: code(str(source), language)
    env.filters["rfc822"] = lambda d: format_datetime(datetime.combine(d, time(9), timezone.utc))
    env.globals.update(config, posts=posts, photo=(ROOT / PHOTO).exists() and f"/{PHOTO}",
                       home_photo=(ROOT / HOME_PHOTO).exists() and f"/{HOME_PHOTO}")

    out = {}
    for page in sorted((ROOT / "src/pages").rglob("*.html")):
        path = page.relative_to(ROOT / "src/pages").as_posix()
        out[path] = env.get_template(f"pages/{path}").render(path=path)
    for post in posts:
        if not post["external"]:
            path = f"writing/{post['slug']}.html"
            out[path] = env.get_template("templates/post.html").render(path=path, post=post)
    # /writing/ and /projects/ on their own go to the matching index page.
    for section in ("writing", "projects"):
        out[f"{section}/index.html"] = env.get_template("templates/redirect.html").render(
            target=f"/{section}.html"
        )

    listed = [p for p in out if p != "404.html" and not p.endswith("/index.html")]
    out["sitemap.xml"] = env.get_template("templates/sitemap.xml").render(paths=listed)
    out["feed.xml"] = env.get_template("templates/feed.xml").render()
    return {path: text.strip() + "\n" for path, text in out.items()}


def stale_pages(out):
    """Generated pages in subfolders whose source has gone."""
    folders = ("writing", "projects")
    return [p for f in folders for p in (ROOT / f).glob("*.html")
            if p.relative_to(ROOT).as_posix() not in out]


def new_post(title):
    path = POSTS / f"{date.today()}-{slugify(title)}.md"
    if path.exists():
        raise SystemExit(f"{path.name} already exists")
    path.write_text(f"---\ntitle: {title}\ntopic: \nsummary: \ndraft: true\n---\n\n", encoding="utf-8")
    print(f"Created {path.relative_to(ROOT)}")


def main(args):
    if args[:1] == ["new"] and len(args) == 2:
        return new_post(args[1])
    if args not in ([], ["--check"]):
        raise SystemExit(__doc__)
    out = render()
    changed = [p for p, text in out.items()
               if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != text]
    stale = stale_pages(out)
    if args == ["--check"]:
        if changed or stale:
            raise SystemExit("Out of date, run python build.py: "
                             + ", ".join(changed + [p.name for p in stale]))
        return print("Pages are up to date")
    for path in changed:
        (ROOT / path).parent.mkdir(exist_ok=True)
        (ROOT / path).write_text(out[path], encoding="utf-8")
    for path in stale:
        path.unlink()
    print(f"{len(out)} files, {len(changed)} changed, {len(stale)} removed")


if __name__ == "__main__":
    main(sys.argv[1:])
