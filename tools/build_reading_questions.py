"""Build the bilingual reading guide, its RSS feeds and the reusable question records."""
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape, unescape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "https://zeno62.github.io/field-of-possibility/"
LICENSE = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
DISCUSS = "https://github.com/Zeno62/field-of-possibility/discussions"
LANGS = {"zh": "zh-Hans", "en": "en"}
GROUPS = {
    "life": ("日常的一句话", "Everyday situations"),
    "practice": ("书中的十个处境", "Ten situations from the book"),
    "ai": ("AI、生命与科学", "AI, life and science"),
    "reading": ("读书时会遇到的疑问", "Questions about the book"),
}
TITLES = {"zh": "从一个问题读《可能性网络》", "en": "Field of Possibility in questions"}
SLUGS = ["a-remark", "wanting-more", "leaving", "waiting-for-results", "past-hurt",
         "a-mistake", "family-roles", "love", "my-choice", "loss"]
FIRST_PUBLISHED = "2026-12-02"


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def plain(fragment):
    return unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def chapter_label(chapter, lang):
    if chapter.startswith("chapter-"):
        n = int(chapter.split("-")[1])
        return f"第 {n} 章" if lang == "zh" else f"Chapter {n}"
    labels = {"afterword": ("后记", "Afterword"), "appendix-a": ("附录 A", "Appendix A"),
              "front-matter": ("卷首", "Opening note")}
    return labels[chapter][lang == "en"]


def read_entries(lang, guides):
    locale = LANGS[lang]
    chapter_file = DOCS / locale / "chapters/chapter-10.html"
    html = chapter_file.read_text(encoding="utf-8")
    entries = []
    for i, slug in enumerate(SLUGS, start=1):
        part = re.search(rf'<h2 id="q{i}">(.+?)</h2>(.*?)(?=<h2 )', html, re.S)
        heading, body = part.groups()
        title = re.split(r"[|｜]", plain(heading), maxsplit=1)[1].strip()
        body = body.strip().removesuffix("<hr/>").strip()
        paragraphs = [plain(x) for x in re.findall(r"<(?:p|pre)>(.*?)</(?:p|pre)>", body, re.S)]
        assert paragraphs and all(paragraphs)
        entries.append((slug, "practice", "book", "chapter-10", f"#q{i}", title, paragraphs, body, FIRST_PUBLISHED))
    for guide in guides:
        g = guide[lang]
        paragraphs = g["paragraphs"]
        body = "".join(f"<p>{escape(p)}</p>" for p in paragraphs)
        entries.append((guide["id"], guide["group"], "guide", guide["chapter"], guide.get("anchor", ""),
                        g["question"], paragraphs, body, guide["published"]))
    rows = []
    for slug, group, kind, chapter, anchor, title, paragraphs, body, published in entries:
        if not re.fullmatch(r"[a-z0-9-]+", slug) or group not in GROUPS:
            raise ValueError(slug)
        date.fromisoformat(published)
        source = DOCS / locale / "chapters" / (chapter + ".html")
        if not source.is_file() or (anchor and f'id="{anchor[1:]}"' not in source.read_text(encoding="utf-8")):
            raise ValueError(f"Missing source for {slug} in {lang}")
        rows.append(dict(id=slug, language=lang, question=title, answer="\n\n".join(paragraphs),
                         kind=kind, group=group, chapter=chapter, published=published,
                         source_url=f"{BASE}{locale}/chapters/{chapter}.html{anchor}",
                         url=f"{BASE}{locale}/questions/{slug}.html", html=body))
    assert len(rows) == len({r["id"] for r in rows})
    return rows


def page(lang, name, desc, slug, content):
    locale = LANGS[lang]
    other = "en" if lang == "zh" else "zh-Hans"
    base = f"{BASE}{locale}/questions/"
    reader = "白皮书全文" if lang == "zh" else "Full book"
    index = "所有问答" if lang == "zh" else "All questions"
    feedback = "读者讨论" if lang == "zh" else "Reader discussions"
    language_link = "English" if lang == "zh" else "中文"
    return f'''<!doctype html>
<html lang="{locale}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(name)}</title><meta name="description" content="{escape(desc, quote=True)}">
<link rel="canonical" href="{base}{slug}"><link rel="alternate" hreflang="{other}" href="{BASE}{other}/questions/{slug}">
<link rel="alternate" type="application/rss+xml" title="{escape(TITLES[lang])}" href="feed.xml">
<link rel="stylesheet" href="../../assets/css/v5.css">
<style>.guide{{max-width:49rem}} .guide h1{{font-size:clamp(1.9rem,5vw,3.15rem);line-height:1.24}} .guide h2{{font-size:1.4rem}} .guide blockquote{{margin-inline:0;padding-inline-start:1rem;border-inline-start:2px solid var(--line-strong)}} .guide pre{{white-space:pre-wrap}} .guide li{{margin:.45rem 0}} .guide .byline{{color:var(--muted);font-size:.9rem}} @media(max-width:560px){{nav.top{{gap:.4rem 1rem;position:static}} nav .brand{{width:100%}} .guide{{padding-top:2rem}}}}</style>
</head><body><nav class="top"><a class="brand" href="../official-v5.html">{reader}</a><a href="./">{index}</a><a lang="{other}" href="../../{other}/questions/{slug}">{language_link}</a><a href="feed.xml">RSS</a></nav>
<main class="guide">{content}</main><footer><a href="{DISCUSS}">{feedback}</a> · Zeno · <a rel="license" href="{LICENSE}">CC BY-NC-SA 4.0</a></footer></body></html>
'''


def make_feed(rows, lang):
    root = ET.Element("rss", version="2.0")
    channel = ET.SubElement(root, "channel")
    base = f"{BASE}{LANGS[lang]}/questions/"
    for tag, text in (("title", TITLES[lang]), ("link", base), ("description", TITLES[lang]), ("language", LANGS[lang])):
        ET.SubElement(channel, tag).text = text
    for r in sorted(rows, key=lambda v: v["published"], reverse=True):
        item = ET.SubElement(channel, "item")
        moment = datetime.fromisoformat(r["published"]).replace(tzinfo=timezone.utc)
        for tag, text in (("title", r["question"]), ("link", r["url"]), ("guid", r["url"]),
                          ("pubDate", format_datetime(moment, usegmt=True)), ("description", r["html"])):
            ET.SubElement(item, tag).text = text
    return ET.tostring(root, encoding="utf-8", xml_declaration=True).decode() + "\n"


def build():
    guides = json.loads((ROOT / "outreach/reading-questions.json").read_text(encoding="utf-8"))
    export = []
    for lang, locale in LANGS.items():
        folder = DOCS / locale / "questions"
        rows = read_entries(lang, guides)
        intro = ("从你正碰到的一件事开始。每一问都可以单独阅读，再沿出处回到书里。"
                 if lang == "zh" else "Start with something on your mind. Read one answer, then follow its source into the book.")
        sections = [f'<h1>{TITLES[lang]}</h1><p>{intro}</p>']
        for group, names in GROUPS.items():
            listing = "".join(f'<li><a href="{r["id"]}.html">{escape(r["question"])}</a></li>'
                              for r in rows if r["group"] == group)
            sections.append(f'<section><h2>{names[lang == "en"]}</h2><ul>{listing}</ul></section>')
        save(folder/"index.html", page(lang, TITLES[lang], intro, "", "".join(sections)))
        for r in rows:
            source_title = chapter_label(r["chapter"], lang)
            if r["kind"] == "book":
                byline = "Zeno《可能性网络》v5.1 原文" if lang == "zh" else "From Zeno’s Field of Possibility, v5.1"
            else:
                byline = "据《可能性网络》v5.1 编写的阅读问答" if lang == "zh" else "A reading companion to Field of Possibility, v5.1"
            link_title = "回到原文" if lang == "zh" else "Read the source"
            content = (f'<h1>{escape(r["question"])}</h1><p class="byline">{byline}</p>'
                       f'<article>{r["html"]}</article><p><a href="{r["source_url"]}">{link_title} · {source_title}</a></p>')
            save(folder/(r["id"]+".html"), page(lang, r["question"], r["answer"][:150], r["id"]+".html", content))
            export.append({k:v for k,v in r.items() if k != "html"})
        save(folder/"feed.xml", make_feed(rows, lang))
    save(DOCS/"questions/reading-questions.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in export))


if __name__ == "__main__":
    build()
