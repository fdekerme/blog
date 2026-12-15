#!/usr/bin/env python3
"""build.py -- convert the Markdown files in src/ into web pages in docs/.

Usage:   python3 build.py

  src/posts/hello.md             ->  docs/hello.html
  src/about.md (any src/*.md)    ->  docs/about.html
  src/index.md + list of posts   ->  docs/index.html

Each post starts with:
  ---
  title: My trip
  date: 2026-12-01
  ---

Needs only Python 3 (standard library) and pandoc.
"""

# Copyright (C) 2026 François de Kermenguy
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version. It is distributed WITHOUT ANY WARRANTY. See LICENSE.

import datetime
import re
import shutil
import subprocess
import sys
from pathlib import Path

# --- Settings ---------------------------------------------------------------
SITE_TITLE = "François de Kermenguy's Personal Site"
AUTHOR = "François de Kermenguy"
# The footer of every page. This is HTML, not Markdown: write links as
# <a href="https://...">text</a>, and use <br> for a line break.
# TEXT_NOTICE is the copyright line of each page; a post with a "license:"
# line in its header shows that instead (e.g. an essay from a journal).
YEAR = datetime.date.today().year
TEXT_NOTICE = (f"Copyright &copy; 2023–{YEAR} {AUTHOR}. Verbatim copying and "
               "redistribution of this entire page are permitted provided this "
               "notice is preserved. Third-party images and quotations belong "
               "to their authors.")
LICENSE_NOTICE = ('This site is plain HTML made with <a href="https://pandoc.org">'
                  'pandoc</a> and a short Python script (<a href="https://github.com/'
                  'fdekerme/blog">GitHub</a>). It uses no JavaScript and no cookies. '
                  'Visits are counted anonymously with <a href="https://www.'
                  'goatcounter.com">GoatCounter</a>, which collects no personal data.')
# Visitor counter: your GoatCounter code (the NAME in NAME.goatcounter.com).
# Leave empty ("") to turn counting off.
GOATCOUNTER = "fdekerme"
# ----------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent     # the project folder
SRC, DOCS = ROOT / "src", ROOT / "docs"
YEAR_HEADING = re.compile(r"^# *([0-9]{4}) *$")


def fail(message):
    """Print an error and stop."""
    sys.exit(f"ERROR: {message}")


def pandoc(*args, text=None):
    """Run pandoc (from the project folder) and return what it prints."""
    result = subprocess.run(["pandoc", *args], input=text, cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        fail(f"pandoc failed:\n{result.stderr}")
    return result.stdout


def page(out, *args, text=None):
    """Make docs/<out> with the options every page uses.
    args: the input file and extra options; text: Markdown to use instead of a file."""
    pandoc("--standalone", "--wrap=none", "--math-method=mathml",
           "--template=templates/template.html",
           "--include-before-body=templates/nav.html",
           f"-Vgoatcounter={GOATCOUNTER}", f"-Vpagepath=/{out}",
           f"-Vsitetitle={SITE_TITLE}", f"-Vtextnotice={TEXT_NOTICE}",
           f"-Vcopyright={LICENSE_NOTICE}",
           *args, "-o", f"docs/{out}", text=text)


def header_line(path, key):
    """The value of the first "key: value" line of a file, quotes removed."""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{key}:"):
            return line[len(key) + 1:].strip().replace('"', "")
    return ""


# 1. Start from an empty docs/ and copy the static files (images, favicon...).
shutil.rmtree(DOCS, ignore_errors=True)
shutil.copytree(SRC / "static", DOCS)
(DOCS / ".nojekyll").touch()            # tell GitHub Pages to serve files as-is
# Images kept next to the posts (src/posts/2026/images/photo.jpg) go to
# docs/images/, so a post writes them as ![caption](images/photo.jpg).
(DOCS / "images").mkdir(exist_ok=True)
for img in sorted(SRC.glob("posts/images/*")) + sorted(SRC.glob("posts/*/images/*")):
    if not img.is_file() or img.name.startswith("."):
        continue
    if (DOCS / "images" / img.name).exists():
        fail(f"two images are named {img.name}; rename one")
    shutil.copy2(img, DOCS / "images")

# 2. Convert each post; remember (date, slug, title) for the main page.
posts = []
# Posts can sit in src/posts/ or in year folders like src/posts/2026/.
for f in sorted(SRC.glob("posts/*.md")) + sorted(SRC.glob("posts/*/*.md")):
    slug = f.stem                       # 2026/hello-world.md -> hello-world
    if (DOCS / f"{slug}.html").exists():
        fail(f"two posts are named {slug}.md; rename one")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
        fail(f"rename {f.relative_to(ROOT)} (only letters, digits, - and _; no spaces)")
    title = header_line(f, "title") or slug.replace("-", " ")
    date = header_line(f, "date").replace("'", "").replace(" ", "")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
        fail(f"{f.relative_to(ROOT)} needs a line 'date: YYYY-MM-DD' under the title")

    page(f"{slug}.html", str(f.relative_to(ROOT)),
         f"--metadata=date={date}", f"--metadata=title={title}")
    posts.append((date, f"[{title}]({slug}.html)"))
    print(f"{f.relative_to(ROOT)} -> docs/{slug}.html")

# 3. Main page: the intro of src/index.md (everything above the first "# YEAR"),
#    then ONE feed mixing the news items and the articles, grouped by year,
#    newest first. In src/index.md news items look like:
#        # 2026
#        - 11-29: some text
lines = (SRC / "index.md").read_text(encoding="utf-8").splitlines()
first = next((i for i, line in enumerate(lines) if YEAR_HEADING.match(line)), len(lines))
intro, news_lines = lines[:first], lines[first:]

items = []                              # (YYYY-MM-DD, text)
year = ""
for line in news_lines:
    if m := YEAR_HEADING.match(line):
        year = m.group(1)
    elif m := re.match(r"^- *([0-9]{2})-([0-9]{2}): *(.*)$", line):
        items.append((f"{year}-{m.group(1)}-{m.group(2)}", m.group(3)))
    elif m := re.match(r"^- *(.*)$", line):
        items.append((f"{year}-99-99", m.group(1)))  # no date: top of its year
items += posts
# Newest first; items with the same date keep their order (news, then posts).
items.sort(key=lambda item: item[0], reverse=True)

home = "\n".join(intro) + "\n"
year = ""
for date, text in items:
    if date[:4] != year:
        year = date[:4]
        home += f"\n### {year}\n\n"
    home += f"- {text}\n"               # the date is only used for sorting
page("index.html", "-f", "markdown", "-Vhome", f"--metadata=title={SITE_TITLE}",
     text=home)
print("src/index.md -> docs/index.html")

# 4. Every other page in src/ (about.md, cv.md...) -> docs/NAME.html
for f in sorted(SRC.glob("*.md")):
    name = f.stem
    if name == "index":                 # the main page is built above
        continue
    if name == "cv":
        # CV: src/cv.md, then each file of src/cv/ as a drop-down (<details>).
        cv = f.read_text(encoding="utf-8")
        for s in sorted(SRC.glob("cv/*.md")):
            cv += f"\n\n<details>\n<summary>{header_line(s, 'title')}</summary>\n"
            cv += pandoc(str(s.relative_to(ROOT)), "--wrap=none",
                         "--shift-heading-level-by=1", "-t", "html")
            cv += "\n</details>\n"
        page("cv.html", "-f", "markdown", text=cv)
    else:
        page(f"{name}.html", str(f.relative_to(ROOT)))
    print(f"{f.relative_to(ROOT)} -> docs/{name}.html")

print("Done. Preview: python3 -m http.server -d docs  (then open http://localhost:8000)")
