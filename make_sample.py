"""Writes made-up drafts for three sites."""
from pathlib import Path

SHARED = ("A leaking tap wastes water every hour and raises your bill. Turn off the supply, "
          "remove the handle, replace the washer and tighten everything again before testing.")


def page(title, description, body, link="/contact"):
    return (f'<html><head><title>{title}</title><meta name="description" content="{description}">'
            f'</head><body><h1>{title}</h1><p>{body}</p><a href="{link}">Contact us</a></body></html>')


GOOD = "Learn how to stop a leaking tap in six steps, with the tools you need at home."
drafts = {
    "plumber-a/leak.html": page("How to fix a leaking tap", GOOD, SHARED),
    "plumber-b/leak.html": page("Fixing a dripping tap", GOOD, SHARED),
    "dentist/whitening.html": page("Teeth whitening", "Short.",
                                   "In today's fast-paced world, a smile matters. [insert city] patients.", "#"),
}
for name, html in drafts.items():
    path = Path("sample") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
