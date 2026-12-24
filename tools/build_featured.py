#!/usr/bin/env python3
"""Insert/refresh the home 'pick up' card and the theme strips (home + article list)."""
import re, pathlib, html as H, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_tags import TAGS, read_index_entries, ROOT

def chips(prefix):
    return "".join(
        f'<a class="tag-chip" href="{prefix}{k}.html">{v[0]} <span>{len(v[2])}</span></a>'
        for k, v in sorted(TAGS.items(), key=lambda kv: -len(kv[1][2])))

def strip_block(cls, s):
    return re.sub(r'<!--%s:start-->.*?<!--%s:end-->\s*' % (cls, cls), "", s, flags=re.S)

entries = read_index_entries()
newest = max(entries, key=lambda k: (entries[k]["date"], k))
e = entries[newest]
src = (ROOT / "posts" / f"{newest}.html").read_text(encoding="utf-8")
def plain(x):
    x = re.sub(r"<br\s*/?>", " ", x)
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", x))).strip()
title_plain = plain(e["title"])
desc = ""
for a in re.findall(r'<div class="answer">(.*?)</div>', src, re.S)[1:] or re.findall(r'<div class="answer">(.*?)</div>', src, re.S):
    t = plain(a)
    if len(t) < 55 or t[:14] in title_plain:   # skip short / title-like answers
        continue
    desc = t if len(t) <= 110 else t[:109].rstrip("、。 ") + "…"
    break

# ---------- home ----------
p = ROOT / "index.html"
s = strip_block("featured", p.read_text(encoding="utf-8"))
block = f'''<!--featured:start-->
<div class="featured">
  <div class="featured-inner">
    <div class="section-label">pick up</div>
    <a class="featured-card" href="posts/{newest}.html">
      <div class="featured-img"><img src="{e['thumb']}" alt="" loading="lazy"></div>
      <div class="featured-body">
        <div class="featured-date">{e['date']}</div>
        <h2 class="featured-title">{e['title']}</h2>
        <p class="featured-excerpt">{H.escape(desc)}</p>
        <span class="featured-more">read more</span>
      </div>
    </a>
    <div class="theme-strip">
      <div class="section-label">browse by theme</div>
      <div class="tag-row">{chips("tag/")}</div>
    </div>
  </div>
</div>
<!--featured:end-->
'''
s = s.replace('<div class="articles">', block + '\n<div class="articles">', 1)
p.write_text(s, encoding="utf-8")

# ---------- article list ----------
p = ROOT / "article" / "index.html"
s = strip_block("themes", p.read_text(encoding="utf-8"))
block = f'''<!--themes:start-->
<div class="theme-browse">
  <div class="theme-browse-inner">
    <div class="section-label">browse by theme</div>
    <div class="tag-row">{chips("../tag/")}</div>
  </div>
</div>
<!--themes:end-->
'''
s = s.replace('<div class="articles">', block + '\n<div class="articles">', 1)
p.write_text(s, encoding="utf-8")
print("featured:", newest, "|", e["date"])
