"""Stop bad HTML drafts before they go live.

Usage: python prepublish.py drafts_folder     one sub folder per site
Exit code 1 if anything is wrong, so it can block a publish job.
"""
import re
import sys
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path

DUPLICATE = 0.5   # share of 5 word phrases two sites may not have in common
PLACEHOLDER = re.compile(r"lorem ipsum|\[insert[^\]]*\]|\{\{.*?\}\}|\bTODO\b|as an ai language model", re.I)
STOCK_PHRASES = ["in today's fast-paced world", "in the ever-evolving", "delve into",
                 "unlock the power of", "look no further", "it's important to note"]


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.title, self.description, self.h1, self.links = "", "", 0, []
        self.text, self.inside = [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or "").lower() == "description":
            self.description = (a.get("content") or "").strip()
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a":
            self.links.append((a.get("href") or "").strip())
        if tag in ("title", "script", "style"):
            self.inside.append(tag)

    def handle_endtag(self, tag):
        if self.inside and self.inside[-1] == tag:
            self.inside.pop()

    def handle_data(self, data):
        if self.inside:
            if self.inside[-1] == "title":
                self.title += data.strip()
        else:
            self.text.append(data)


def problems(page):
    out = []
    body = " ".join(" ".join(page.text).split())
    if not 10 <= len(page.title) <= 60:
        out.append(f"title is {len(page.title)} characters (10 to 60)")
    if not 50 <= len(page.description) <= 160:
        out.append(f"meta description is {len(page.description)} characters (50 to 160)")
    if page.h1 != 1:
        out.append(f"{page.h1} H1 headings (need 1)")
    if any(link in ("", "#") or "example.com" in link for link in page.links):
        out.append("empty or placeholder link")
    for found in PLACEHOLDER.findall(body):
        out.append(f"leftover placeholder: {found}")
    lower = body.lower().replace("\u2019", "'")
    out += [f"stock phrase: {p}" for p in STOCK_PHRASES if p in lower]
    return out


def shingles(page):
    w = re.findall(r"[a-z0-9]+", " ".join(page.text).lower())
    return {tuple(w[i:i + 5]) for i in range(len(w) - 4)}


def check(pages):
    """pages maps 'site/file.html' to HTML. Returns a list of messages."""
    parsed = {name: Page(html) for name, html in sorted(pages.items())}
    out = [f"{name}: {p}" for name, page in parsed.items() for p in problems(page)]
    prints = {name: shingles(page) for name, page in parsed.items()}
    for a, b in combinations(prints, 2):
        if a.split("/")[0] == b.split("/")[0] or not prints[a] or not prints[b]:
            continue
        overlap = len(prints[a] & prints[b]) / len(prints[a] | prints[b])
        if overlap >= DUPLICATE:
            out.append(f"{a} and {b}: {overlap:.0%} the same text on two sites")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1])
    pages = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in root.rglob("*.html")}
    if not pages:
        sys.exit("no .html files found")
    found = check(pages)
    print("\n".join(found) or "All drafts passed.")
    print(f"\n{len(pages)} drafts checked, {len(found)} problem(s)")
    sys.exit(1 if found else 0)
