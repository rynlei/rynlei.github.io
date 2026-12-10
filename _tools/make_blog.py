"""Generate blog.html (the Writing index) and blog/<slug>.html posts from
lab.html's chrome. Posts are HTML fragments in _blog/, one file each:
    title: ...
    date: 2026-12-10
    summary: one sentence
    ---
    <p>body html</p>
Run after make_pages.py:  python3 _tools/make_blog.py
Preview a draft without publishing:  python3 _tools/make_blog.py --preview path/to/draft.html out_dir"""
import re, pathlib, sys, html as H
from datetime import datetime
ROOT = pathlib.Path(__file__).resolve().parents[1]
lab = (ROOT / 'lab.html').read_text()
def one(p, s, flags=re.S):
    m = re.search(p, s, flags); assert m, p; return m
V = "{{ site.time | date: '%s' }}"
header = one(r'<header class="site-header[^"]*">.*?</header>', lab).group(0)
drawer = one(r'<div class="drawer-scrim".*?</aside>', lab).group(0)
footer = one(r'<footer id="contact".*?</footer>', lab).group(0)
m = re.search(r'\n  <div class="mega-scrim".*?\n  </div>', lab, re.S); mega = m.group(0) if m else ''
def rehome(frag, depth):
    pre = '../' * depth
    frag = frag.replace('href="#home"', f'href="{pre}index.html"')
    frag = re.sub(r'href="#([a-z-]+)"', lambda m_: f'href="{pre}index.html#{m_.group(1)}"', frag)
    frag = re.sub(r'(href|src)="(assets/|project-hckh\.html|blog\.html|index\.html)', lambda m_: f'{m_.group(1)}="{pre}{m_.group(2)}', frag)
    return frag
def page(title, desc, body, depth, path):
    pre = '../' * depth
    hdr, mg, dr, ft = (rehome(x, depth) for x in (header, mega, drawer, footer))
    hdr = hdr.replace('site-header nav-apple', 'site-header nav-apple blog-header')
    return f'''---
layout: null
title: {title}
permalink: /{path}
---
<!DOCTYPE html>
<html lang="en-us">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.__revealReady){{document.documentElement.classList.add('reveal-all');}}}},4000);</script>
  <title>{title} &mdash; Darin Lei</title>
  <meta name="description" content="{H.escape(desc, quote=True)}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="{pre}favicon.ico?v={V}" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="{pre}assets/img/favicon-32.png?v={V}">
  <link rel="apple-touch-icon" sizes="180x180" href="{pre}assets/img/apple-touch-icon.png?v={V}">
  <link rel="stylesheet" href="{pre}assets/css/onepage.css?v={V}">
  <link rel="stylesheet" href="{pre}assets/css/lab.css?v={V}">
  <link rel="stylesheet" href="{pre}assets/css/blog.css?v={V}">
</head>
<body class="proto lab">

  {hdr}{mg}

  {dr}

  <main class="ap blog" id="top">
{body}
  </main>

{ft}
  <a href="#top" class="to-top" aria-label="Back to top"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></a>
  <script src="{pre}assets/js/site.js?v={V}"></script>
  <script src="{pre}assets/js/lab-top.js?v={V}"></script>
  <script src="{pre}assets/js/nav-pill.js?v={V}"></script>
</body>
</html>
'''
def parse(src):
    meta, body = src.split('\n---\n', 1)
    d = dict(l.split(':', 1) for l in meta.strip().split('\n'))
    d = {k.strip(): v.strip() for k, v in d.items()}
    d['dt'] = datetime.strptime(d['date'], '%Y-%m-%d')
    return d, body.strip()
def nice(dt): return dt.strftime('%B %-d, %Y')
def crumbs(items):
    return '<nav class="sup-crumbs" aria-label="Breadcrumb">' + ' <span aria-hidden="true">&rsaquo;</span> '.join(f'<a href="{h}">{l}</a>' if h else f'<span>{l}</span>' for h, l in items) + '</nav>'
def post_body(d, body, depth):
    pre = '../' * depth
    return f'''    <article class="sup">
      {crumbs([(pre + 'index.html', 'Darin Lei'), (pre + 'blog.html', 'Writing'), (None, d['title'])])}
      <h1>{d['title']}</h1>
      <p class="sup-summary">{d.get('summary', '')}</p>
      <div class="sup-body">
{body}
      </div>
      <footer class="sup-foot">
        <p class="sup-published">Published {nice(d['dt'])}</p>
        <p class="sup-back"><a href="{pre}blog.html">&larr; All writing</a></p>
      </footer>
    </article>'''
def index_body(posts):
    if posts:
        items = ''.join(f'''
        <li class="sup-item">
          <a href="blog/{slug}.html">{d['title']}</a>
          <p class="sup-item-summary">{d.get('summary', '')}</p>
          <p class="sup-item-date">{nice(d['dt'])}</p>
        </li>''' for slug, d in posts)
        lst = f'<ul class="sup-list">{items}\n      </ul>'
    else:
        lst = '<p class="sup-empty">No posts yet. The first one is on its way; in the meantime the <a href="index.html#publications">publications</a> and the <a href="assets/Darin%20Lei%20CV.pdf">CV</a> are the best record of what I am working on.</p>'
    return f'''    <article class="sup sup-index">
      {crumbs([('index.html', 'Darin Lei'), (None, 'Writing')])}
      <h1>Writing</h1>
      <p class="sup-summary">Short pieces on memory, consciousness and the methods used to study them. Written for a curious reader rather than a specialist, and kept to one idea each.</p>
      {lst}
    </article>'''
def build(src_dir, out_root, index=True):
    posts = []
    for f in sorted(pathlib.Path(src_dir).glob('*.html')):
        d, body = parse(f.read_text()); posts.append((f.stem, d, body))
    posts.sort(key=lambda t: t[1]['dt'], reverse=True)
    out_root = pathlib.Path(out_root); (out_root / 'blog').mkdir(parents=True, exist_ok=True)
    for slug, d, body in posts:
        (out_root / 'blog' / f'{slug}.html').write_text(page(d['title'], d.get('summary', ''), post_body(d, body, 1), 1, f'blog/{slug}.html'))
    if index:
        (out_root / 'blog.html').write_text(page('Writing', 'Short pieces on memory, consciousness and the methods used to study them.', index_body([(s, d) for s, d, _ in posts]), 0, 'blog.html'))
    return posts
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--preview':
        src, out = sys.argv[2], sys.argv[3]
        tmp = pathlib.Path(out) / '_src'; tmp.mkdir(parents=True, exist_ok=True)
        import shutil; shutil.copy(src, tmp / pathlib.Path(src).name)
        posts = build(tmp, out, index=True); print('preview written to', out, [p[0] for p in posts])
    else:
        (ROOT / '_blog').mkdir(exist_ok=True)
        posts = build(ROOT / '_blog', ROOT)
        print('blog.html written;', len(posts), 'posts')
