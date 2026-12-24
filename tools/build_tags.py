#!/usr/bin/env python3
"""Generate theme (tag) pages, insert tag chips and theme-based related articles."""
import re, pathlib, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://7777777.jp"

TAGS = {
 "album":    ("人生を変えた1枚", "そのアーティストの進路を決めてしまった、たった1枚のアルバムをめぐる話。",
              ["article023","article022","article017","article015","article014","article010","article009","article006"]),
 "place":    ("また行きたい場所", "旅先で出会って、どうしてももう一度行きたくなった場所の記憶。",
              ["article022","article020","article018","article013","article002","article001"]),
 "favorite": ("好きなもの、変な癖", "定番メシ、コレクション、どうしてもやめられない癖。その人の輪郭が出る話。",
              ["article023","article021","article020","article016","article015","article012","article008"]),
 "person":   ("会えてよかった人", "この人に会えていなかったら、今の自分はいなかった。",
              ["article021","article018","article013","article008-2"]),
 "freeday":  ("自由な一日", "何も気にせず一日を過ごせるとしたら、どんな一日にする？",
              ["article019","article018","article014"]),
 "moment":   ("時間を止めたい瞬間", "終わってほしくなかった、あの時間のこと。",
              ["article025","article011"]),
 "movie":    ("忘れられない映画", "心を動かされた、一本の映画のワンシーン。",
              ["article025","article007"]),
}

def strip_tags(s):
    s = re.sub(r"<br\s*/?>", " ", s)
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def read_index_entries():
    """slug -> dict(thumb, date, title, tag) taken from the home page listing."""
    s = (ROOT / "index.html").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(
        r'<a class="article-item" href="posts/([^"]+)\.html">\s*'
        r'<div class="article-thumb"><img src="([^"]+)"[^>]*></div>\s*'
        r'<div><div class="article-date">([^<]+)</div>'
        r'<div class="article-title">(.*?)</div>'
        r'<span class="article-tag">([^<]+)</span>', s, re.S):
        out[m.group(1)] = dict(thumb=m.group(2), date=m.group(3),
                               title=m.group(4).strip(), kind=m.group(5))
    return out

def find_block(s, opener):
    """Return (start, end) of a <div ...> block, matching nested divs."""
    i = s.find(opener)
    if i < 0:
        return None
    depth, j = 0, i
    for m in re.finditer(r"<div\b|</div>", s[i:]):
        if m.group(0) == "</div>":
            depth -= 1
            if depth == 0:
                j = i + m.end()
                break
        else:
            depth += 1
    return (i, j)

def tags_of(slug):
    return [k for k, (_, _, members) in TAGS.items() if slug in members]

def rarest_first(slug):
    return sorted(tags_of(slug), key=lambda k: len(TAGS[k][2]))

TAG_PAGE_HEAD = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1.0">
  <title>{title} — 7777777</title>
  <meta name="description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="7777777">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:title" content="{title} — 7777777">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{site}/images/og-home.jpg">
  <meta property="og:url" content="{site}/tag/{slug}.html">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{site}/tag/{slug}.html">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
<nav>
  <a href="../index.html" class="nav-logo"><img src="../images/logo.png" alt="7777777" onerror="this.outerHTML='<span class=nav-logo-text>7777777</span>'"></a>
  <div class="nav-links">
    <a href="../index.html">home</a>
    <a href="../article/index.html">article</a>
    <a href="../about/index.html">about</a>
    <a href="../about/index.html#for-artist">for artist</a>
  </div>
</nav>
<div class="tag-page">
  <a class="back-link" href="../article/index.html">article</a>
  <div class="tag-eyebrow">theme</div>
  <h1 class="tag-page-title">{title}</h1>
  <p class="tag-page-desc">{desc}</p>
  <div class="article-list">
{items}
  </div>
  <div class="tag-other">
    <div class="section-label">other themes</div>
    <div class="tag-row">
{others}
    </div>
  </div>
</div>
<footer>
  <div class="footer-inner">
    <div>
      <div class="footer-logo">7777777</div>
      <div class="footer-tagline">private media of up and coming artist</div>
      <div class="footer-director">director : ko shinonome</div>
    </div>
    <div class="sns-links">
      <a class="sns-btn" href="https://www.instagram.com/7777777japan" target="_blank"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>Instagram</a>
      <a class="sns-btn" href="https://www.twitter.com/7777777japan" target="_blank"><svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.746l7.73-8.835L1.254 2.25H8.08l4.253 5.622 5.91-5.622zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>X</a>
    </div>
  </div>
</footer>
</body>
</html>
"""

def item_html(slug, e, prefix=".."):
    thumb = e["thumb"]
    if not thumb.startswith("http"):
        thumb = prefix + "/" + thumb.lstrip("./")
    return (f'    <a class="article-item" href="{prefix}/posts/{slug}.html">\n'
            f'      <div class="article-thumb"><img src="{thumb}" alt="" loading="lazy"></div>\n'
            f'      <div><div class="article-date">{e["date"]}</div>'
            f'<div class="article-title">{e["title"]}</div>'
            f'<span class="article-tag">{e["kind"]}</span></div>\n'
            f'    </a>')

def main():
    entries = read_index_entries()
    (ROOT / "tag").mkdir(exist_ok=True)

    # ---- tag pages -------------------------------------------------
    for slug, (title, desc, members) in TAGS.items():
        items = "\n".join(item_html(m, entries[m]) for m in members if m in entries)
        others = "\n".join(
            f'      <a class="tag-chip" href="{k}.html">{v[0]} <span>{len(v[2])}</span></a>'
            for k, v in TAGS.items() if k != slug)
        (ROOT / "tag" / f"{slug}.html").write_text(
            TAG_PAGE_HEAD.format(title=title, desc=desc, slug=slug, site=SITE,
                                 items=items, others=others), encoding="utf-8")

    # ---- chips + theme-based related articles in each post ---------
    for slug, e in entries.items():
        p = ROOT / "posts" / f"{slug}.html"
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        mine = rarest_first(slug)

        chips = ""
        if mine:
            chips = ('<div class="article-tags"><div class="section-label">theme</div><div class="tag-row">'
                     + "".join(f'<a class="tag-chip" href="../tag/{k}.html">{TAGS[k][0]}</a>' for k in mine)
                     + "</div></div>")

        # pick related: same theme, rarest theme first, newest first
        picked = []
        for k in mine:
            for m in TAGS[k][2]:
                if m != slug and m in entries and m not in picked:
                    picked.append(m)
            if len(picked) >= 2:
                break
        if len(picked) < 2:  # fall back to neighbours by date
            order = sorted(entries, key=lambda x: entries[x]["date"], reverse=True)
            for m in order:
                if m != slug and m not in picked:
                    picked.append(m)
                if len(picked) >= 2:
                    break
        picked = picked[:2]

        label = "read next" if mine else "other articles"
        rel = ('<div class="related-section"><div class="section-label">' + label + '</div>'
               '<div class="related-grid">'
               + "".join(
                   f'<a class="related-item" href="{m}.html">'
                   f'<img class="related-thumb" src="{entries[m]["thumb"] if entries[m]["thumb"].startswith("http") else "../" + entries[m]["thumb"].lstrip("./")}" alt="" loading="lazy">'
                   f'<div class="related-date">{entries[m]["date"]}</div>'
                   f'<div class="related-title">{entries[m]["title"]}</div></a>'
                   for m in picked)
               + "</div></div>")

        # remove any blocks left by a previous run, then insert fresh ones
        while True:
            span = find_block(s, '<div class="article-tags">')
            if not span:
                break
            s = s[:span[0]] + s[span[1]:]
        span = find_block(s, '<div class="related-section">')
        if span:
            s = s[:span[0]] + chips + rel + s[span[1]:]
        else:
            s = re.sub(r"(</div>\s*<footer)", chips + rel + r"\1", s, count=1)
        p.write_text(s, encoding="utf-8")

    print("tag pages:", len(TAGS), "| posts updated:", len(entries))

if __name__ == "__main__":
    main()
