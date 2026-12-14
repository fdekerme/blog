# My website

Plain HTML pages: no JavaScript, no trackers, no external files.

You write Markdown files in `src/`. One command turns them into web pages in `docs/`.
The whole folder is one git repository, and GitHub Pages serves the `docs/` folder.

```
src/                 <- YOU EDIT THIS
  index.md           intro text at the top of the main page
  about.md           the About page
  posts/             one Markdown file per article
  static/ 
  drafts/
  copied as-is into docs/: images, favicon, CNAME
templates/
  template.html      the HTML around every page (styles, footer)
  nav.html           the links at the top of every page
build.py             the one command (Python 3 + pandoc)
build.sh             older Bash version of build.py, kept as a backup
docs/                <- GENERATED web pages (never edit; rebuilt from scratch each time)
```

## Build and preview

```sh
python3 build.py
python3 -m http.server -d docs     # then open http://localhost:8000 (Ctrl-C to stop)
```

## Add an article

Create a Markdown file in `src/posts/`, e.g. `src/posts/my-trip.md`, starting with a
title and a date (`YYYY-MM-DD`):

```markdown
---
title: My trip
date: 2026-12-01
---

Text of the article...
```

Run `python3 build.py`. You get `docs/my-trip.html`, listed on the main page by date
(newest first). Use only letters, digits, `-` and `_` in the file name.

Markdown features: math with `$...$` or `$$...$$`, code blocks with a language
(```` ```python ````) get syntax highlighting, and images go in `src/static/images/`,
written as `![description](images/photo.jpg)`. See `src/posts/hello-world.md`.

## The pandoc command

`build.py` runs pandoc once per file (with Python's `subprocess`; it needs nothing
but the Python 3 that comes with macOS). For one article, it's essentially:

```sh
pandoc src/posts/my-trip.md --standalone --math-method=mathml \
  --template=templates/template.html --include-before-body=templates/nav.html \
  --metadata=date=2026-12-01 --metadata=title="My trip" -o docs/my-trip.html
```

| Option | Meaning |
|---|---|
| `--standalone` | write a complete page, not a fragment |
| `--math-method=mathml` | equations drawn by the browser, no JavaScript |
| `--template=...` | wrap the page in this site's HTML template |
| `--include-before-body=...` | add the navigation links at the top |
| `--metadata=...` | set the date and title shown on the page |
| `-o ...` | the output file |

The simplest form: `pandoc file.md -s -o file.html`.

## Other pages and news

- Every `src/NAME.md` (other than `index.md`) becomes `docs/NAME.html`. The CV pages
  (`cv.md`, `education.md`, `publications.md`...) work this way. To add a page,
  create the file and link to it from `src/cv.md` or `templates/nav.html`.
- The **News** list is in `src/index.md`. Add new lines at the top.

## The old Bash script

`build.sh` is the previous version of the build, kept in case you want it. `bash build.sh`
still makes the same site, but its settings (title, notices, GoatCounter code) are
separate from those in `build.py`: if you change one, change the other too.

## Change the look

Edit `templates/template.html` (styles, footer) and `templates/nav.html` (top links).
Your site title, name and license notice are the settings at the top of `build.py`.

## Publish on GitHub Pages

**Once:**

1. On GitHub, create an empty **public** repository (free Pages requires public),
   e.g. `blog`.
2. In this folder:
   ```sh
   python3 build.py
   git init -b main
   git add .
   git commit -m "First version"
   git remote add origin https://github.com/USERNAME/blog.git
   git push -u origin main
   ```
3. On GitHub, go to Settings > Pages and choose *Deploy from a branch*, branch `main`, folder `/docs`.
4. After a minute, the site is at `https://USERNAME.github.io/blog/`. If you named the
   repository `USERNAME.github.io`, it's at `https://USERNAME.github.io/`.

**Each time you publish:**

```sh
python3 build.py
git add -A && git commit -m "New article" && git push
```

Everything you commit is public, so don't commit drafts you don't want seen. Keep them
outside `src/posts/`, or in a folder listed in `.gitignore`.

### Custom domain (optional)

1. Create `src/static/CNAME` containing one line, e.g. `www.example.org`.
2. At your domain registrar, add DNS records:
   - `www.example.org`: a `CNAME` record to `USERNAME.github.io`
   - bare `example.org`: `A` records to `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153`
3. Rebuild, push, then enter the domain in Settings > Pages and tick *Enforce HTTPS*.

## Licence

- **Code** (`build.py`, `build.sh`, `templates/`): GNU General Public License v3 or later.
  See [LICENSE](LICENSE).
- **Content** (texts and own images): copyright François de Kermenguy. Verbatim
  copying and redistribution of an entire page are permitted provided the notice is
  preserved. See [LICENSE-content](LICENSE-content). Third-party images and
  quotations belong to their authors.
- A post can show its own notice (for example an essay first published in a
  journal) with a line in its header:
  `license: "© 2023 Publisher. Originally published in *Journal*, doi:..."`
