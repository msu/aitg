#!/usr/bin/env python3
"""Build the essay pages from the htmx.org sources.

Run: python3 essays/build.py [path to the htmx clone]
It reads each essay from origin/master of the htmx clone, so run `git fetch` there first.
"""
import html, re, subprocess, sys, pathlib

HTMX = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "~/Projects/bigskysoftware/htmx").expanduser()
OUT = pathlib.Path(__file__).resolve().parent
ESSAYS = ["universities-and-ai", "yes-and"]

def source(slug):
    return subprocess.run(["git", "-C", str(HTMX), "show", f"origin/master:www/content/essays/{slug}.md"],
                          check=True, capture_output=True, text=True).stdout

def front(text):
    m = re.match(r"\+\+\+\n(.*?)\n\+\+\+\n", text, re.S)
    meta, body = m.group(1), text[m.end():]
    title = re.search(r'^title = "(.*)"', meta, re.M).group(1)
    date = re.search(r"^date = (\S+)", meta, re.M).group(1)
    d = re.search(r'^description = """\\?\n(.*?)"""', meta, re.M | re.S)
    desc = re.sub(r"\\\n\s*", "", d.group(1)).strip() if d else ""
    desc = re.sub(r"\s+", " ", desc)
    return title, date, desc, body

def links(body):
    def fix(m):
        slug = m.group(1)
        return f"]({slug}.html{m.group(2) or ''})" if slug in ESSAYS else f"](https://htmx.org/essays/{slug}/{m.group(2) or ''})"
    body = re.sub(r"\]\(@/essays/([\w-]+)\.md(#[\w-]+)?\)", fix, body)
    return re.sub(r"\]\(/", "](https://htmx.org/", body)

def pandoc(md):
    return subprocess.run(["pandoc", "-f", "markdown-implicit_figures", "-t", "html5"],
                          input=md, check=True, capture_output=True, text=True).stdout

HEAD = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <script src="../gate.js"></script>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} - AITG</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="../assets/wordmark.svg" type="image/svg+xml">
  <link rel="icon" href="../assets/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
  <meta name="theme-color" content="#162960">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="AITG">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="https://aitg.cs.montana.edu/essays/{page}">
  <meta property="og:image" content="https://aitg.cs.montana.edu/assets/social.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,600;0,700;1,400&family=IBM+Plex+Serif:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="essays.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="top">
    <a class="brand" href="../">
      <img src="../assets/wordmark.svg" alt="" width="44" height="44">
      <span class="brand-text">
        <span class="brand-name">AITG</span>
        <span class="brand-sub">AI Transformation Group</span>
      </span>
    </a>
    <button class="menu-btn" type="button" aria-label="Menu" aria-controls="site-nav" aria-expanded="false" onclick="this.setAttribute('aria-expanded', this.parentNode.classList.toggle('open'))"><i></i><i></i><i></i></button>
    <nav id="site-nav" aria-label="Main" onclick="this.parentNode.classList.remove('open')">
      <a href="../#work">Work</a>
      <a href="../stories/">Stories</a>
      <a href="../#lab">Lab</a>
      <a href="./">Essays</a>
      <a href="../#about">About</a>
    </nav>
  </header>
"""
FOOT = """
  <footer class="foot">
    <span>AITG &middot; Montana State University</span>
    <a class="mono" href="mailto:carson.gross@montana.edu">carson.gross@montana.edu</a>
  </footer>
</body>
</html>
"""

rows = []
for slug in ESSAYS:
    title, date, desc, body = front(source(slug))
    rows.append((date, slug, title, desc))
    e = lambda s: html.escape(s, quote=True)
    page = HEAD.format(title=e(title), desc=e(desc), canonical=f"https://htmx.org/essays/{slug}/", page=f"{slug}.html")
    page += f"""
  <main id="main" class="essay band">
    <p class="kicker"><a href="./">// Essays</a></p>
    <h1>{e(title)}</h1>
    <p class="byline">Carson Gross &middot; {date} &middot; First published on <a href="https://htmx.org/essays/{slug}/">htmx.org</a></p>
    <article class="prose">
{pandoc(links(body))}
    </article>
  </main>
""" + FOOT
    (OUT / f"{slug}.html").write_text(page)

rows.sort(reverse=True)
items = "\n".join(f"""      <li><a href="{s}.html"><span class="date">{d}</span><span class="title">{html.escape(t)}</span><span class="note">{html.escape(desc)}</span></a></li>""" for d, s, t, desc in rows)
index = HEAD.format(title="Essays", desc="Essays by Carson Gross on AI, software, and the university.",
                    canonical="https://aitg.cs.montana.edu/essays/", page="") + f"""
  <main id="main" class="band essays-index">
    <h1 class="essays-h1"><span class="idx">//</span> Essays</h1>
    <p class="section-lede">Essays on AI, software, and the university, by Carson Gross. First published on <a href="https://htmx.org/essays/">htmx.org</a>.</p>
    <ul class="log">
{items}
    </ul>
  </main>
""" + FOOT
(OUT / "index.html").write_text(index)
print("built", len(rows), "essays")
