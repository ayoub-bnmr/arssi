#!/usr/bin/env python3
"""Static site builder for the Ayoub Bnmr network sites.

Reads content/*.md (front matter + a small Markdown subset), writes HTML pages,
sitemap.xml, feed.xml and robots.txt. Standard library only.
"""
import html
import json
import os
import re
import sys
from datetime import date, datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
OUT = ROOT
CONFIG = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))


def script_ver(rel):
    """Cache-busting hash for a site asset."""
    import hashlib
    p = os.path.join(str(ROOT), rel)
    if not os.path.exists(p):
        return "0"
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8]

def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def md(text):
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        st = ln.strip()
        if not st:
            i += 1
            continue
        if st.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(esc(lines[i]))
                i += 1
            i += 1
            out.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
            continue
        if st.startswith("<"):
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i])
                i += 1
            out.append("\n".join(buf))
            continue
        m = re.match(r"^(#{2,4})\s+(.*)$", st)
        if m:
            lvl = len(m.group(1))
            txt = m.group(2)
            anchor = re.sub(r"[^a-z0-9]+", "-", txt.lower()).strip("-")
            out.append(f'<h{lvl} id="{anchor}">{inline(txt)}</h{lvl}>')
            i += 1
            continue
        if st.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            body = [c for c in cells[1:] if not all(re.fullmatch(r":?-{2,}:?", x or "-") for x in c)]
            head = cells[0]
            t = ["<div class=\"table-wrap\"><table><thead><tr>"]
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if re.match(r"^[-*]\s+", st):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(inline(re.sub(r"^[-*]\s+", "", lines[i].strip())))
                i += 1
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", st):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(inline(re.sub(r"^\d+\.\s+", "", lines[i].strip())))
                i += 1
            out.append("<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>")
            continue
        if st.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(inline(lines[i].strip().lstrip(">").strip()))
                i += 1
            out.append("<blockquote><p>" + " ".join(buf) + "</p></blockquote>")
            continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,4}\s|[-*]\s|\d+\.\s|\||>|```|<)", lines[i].strip()):
            buf.append(inline(lines[i].strip()))
            i += 1
        out.append("<p>" + " ".join(buf) + "</p>")
    return "\n".join(out)


def parse(path):
    raw = open(path, encoding="utf-8").read()
    meta, body = {}, raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for line in fm.strip().split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                v = v.strip()
                if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]
                meta[k.strip()] = v
    meta.setdefault("slug", os.path.splitext(os.path.basename(path))[0])
    meta.setdefault("lang", CONFIG["default_lang"])
    meta.setdefault("layout", "page")
    meta.setdefault("updated", meta.get("date", ""))
    return meta, body.strip()


def rebase(h, base):
    """Rewrite root-absolute href/src in content to the site's base path.

    The sites are served from a subpath on GitHub Pages (/<repo>/), so a link
    written as /recipes/ would resolve against the account root and 404.
    """
    return re.sub(r'(href|src)="/(?!/)', lambda m: '%s="%s/' % (m.group(1), base), h)



def daily_pick(pages, meta, base):
    """One item chosen by today's date from pages we already publish.

    Nothing is invented: the block is a date rotation over our own articles.
    """
    lang = meta.get("lang") or CONFIG.get("default_lang", "en")
    label = CONFIG.get("daily_label_" + lang) or CONFIG.get("daily_label") or ""
    if not label:
        return ""
    skip = {"", "index", "about", "privacy", "contact", "confidentialite",
            "a-propos", "en", "fr", "ar", "404", "weekly-menu", "menu",
            "concours", "ar/concours", "ar/menu", "piece-du-mois"}
    cands = []
    for p in pages:
        s = p.get("slug") or ""
        if s in skip or s.endswith("/index") or s.endswith("-index"):
            continue
        if (p.get("lang") or CONFIG.get("default_lang", "en")) != lang:
            continue
        if p.get("layout") != "article" or not p.get("title"):
            continue
        cands.append(p)
    if not cands:
        return ""
    cands.sort(key=lambda p: p["slug"])
    day = int(datetime.now(timezone.utc).timestamp() // 86400)
    pick = cands[day % len(cands)]
    today = datetime.now(timezone.utc).date().isoformat()
    return ('<aside class="daily-pick"><h2>%s</h2>'
            '<p><a href="%s">%s</a></p>'
            '<p class="small">%s</p></aside>') % (
        esc(label), url_for(pick), esc(pick["title"]), today)

def url_for(meta):
    base = CONFIG["base_url"].rstrip("/")
    if meta["slug"] == "index":
        return base + "/"
    return f'{base}/{meta["slug"]}/'


def ad_slot(name):
    code = CONFIG.get("ads", {}).get(name, "")
    if not code:
        return ""
    return f'<div class="ad-wrap" data-slot="{name}">{code}</div>'


def render(meta, body, pages):
    c = CONFIG
    base = c["base_url"].rstrip("/")
    title = meta.get("title", c["name"])
    full_title = title if meta["slug"] == "index" else f'{title} | {c["name"]}'
    desc = meta.get("description", c["tagline"])
    url = url_for(meta)
    lang = meta["lang"]
    image = base + "/" + meta.get("image", c.get("default_image", "assets/share.png")).lstrip("/")
    is_article = meta["layout"] == "article"
    checked = meta.get("checked", "")
    date = meta.get("date", "")

    navlist = c.get("nav_" + meta["nav"], c["nav"]) if meta.get("nav") else c["nav"]
    nav = "".join(
        f'<a href="{base}/{n["slug"]}/">{esc(n["label"])}</a>' for n in navlist
    )
    crumbs = [{"@type": "ListItem", "position": 1, "name": (meta.get('label_home') or c.get('label_home','Home')), "item": base + "/"}]
    if meta.get("section"):
        hub = next((p for p in pages if p.get("title") == meta["section"]), None)
        if hub:
            crumbs.append({"@type": "ListItem", "position": 2, "name": meta["section"], "item": url_for(hub)})
    if meta["slug"] != "index":
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": title, "item": url})

    ld = [{
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": c["name"],
        "url": base + "/",
        "inLanguage": lang,
        "publisher": {"@type": "Organization", "name": c["publisher"]},
    }, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}]
    if is_article:
        ld.append({
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": title,
            "description": desc,
            "inLanguage": lang,
            "datePublished": date,
            "dateModified": meta.get("updated") or date,
            "image": image,
            "mainEntityOfPage": url,
            "author": {"@type": "Organization", "name": c["publisher"]},
            "publisher": {"@type": "Organization", "name": c["publisher"]},
        })
        if meta.get("faq") == "yes":
            ld.append({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": faq_entities(body),
            })

    related = ""
    if meta.get("section"):
        rel = [p for p in pages if p.get("section") == meta["section"] and p["slug"] != meta["slug"]][:3]
        if rel:
            related = '<aside class="related"><h2>More in %s</h2><ul>%s</ul></aside>' % (
                esc(meta["section"]),
                "".join(f'<li><a href="{url_for(p)}">{esc(p["title"])}</a></li>' for p in rel),
            )

    gc_tag = ('<script data-goatcounter="%s" async src="//gc.zgo.at/count.js"></script>' % c["goatcounter"]) if c.get("goatcounter") else ""
    printbtn = '<button class="printbtn" onclick="window.print()">Print this page</button>' if meta.get("print") == "yes" else ""

    ads_on = any((c.get("ads", {}).get(k) or "").strip() for k in ("top","mid","bottom"))
    popunder_tag = (c.get("popunder") or "")
    ads_lib_tag = (c.get("ads_lib") or "") if ads_on else ""
    daily = daily_pick(pages, meta, base) if meta["slug"] in ("index", "ar", "fr", "en") else ""
    return f"""<!doctype html>
<html lang="{lang}" dir="{meta.get('dir') or c.get('dir', 'ltr')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{'article' if is_article else 'website'}">
<meta property="og:site_name" content="{esc(c['name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{image}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="{c['csp']}">
<link rel="stylesheet" href="{base}/assets/style.css">
<link rel="alternate" type="application/rss+xml" title="{esc(c['name'])}" href="{base}/feed.xml">
{gc_tag}
{ads_lib_tag}{popunder_tag}
<script src="{base}/assets/ad-guard.js?v=71b9fa38" defer></script>
{('<script src="' + base + '/' + meta["script"].lstrip("/") + '?v=' + script_ver(meta["script"]) + '" defer></script>') if meta.get("script") else ""}
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="{base}/">{esc(c['name'])}</a>
<nav>{nav}</nav>
</div></header>
<main id="main" class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{base}/">{(meta.get('label_home') or c.get('label_home','Home'))}</a>{''.join(f' <span>/</span> <a href="{cr["item"]}">{esc(cr["name"])}</a>' for cr in crumbs[1:])}</nav>
<article>
{printbtn}
<h1>{esc(title)}</h1>
<p class="meta">{f'<time datetime="{date}">' + (meta.get('label_updated') or c.get('label_updated','Updated')) + f' {date}</time>' if date else ''}{(c.get('label_checked_sep',' · Prices and details checked ') + checked) if checked else ''}</p>
{daily}
{rebase(md(body), base)}
</article>
{related}
</main>
<footer class="site"><div class="wrap">
<p>{esc(c['name'])} is an independent guide by {esc(c['publisher'])}.{(' ' + c['footer_note']) if c.get('footer_note') else ''}</p>
<p><a href="{base}/about/">About</a> · <a href="{base}/privacy/">Privacy</a> · <a href="{base}/contact/">Contact</a> · <a href="{base}/sitemap.xml">Sitemap</a></p>
<p class="small">© {datetime.now(timezone.utc).year} {esc(c['publisher'])}. Written by us, in our own words. No article is copied from another site.</p>
</div></footer>
</body>
</html>
"""


def faq_entities(body):
    ents = []
    for m in re.finditer(r"^### (.+?)\n+(.+?)(?=\n### |\Z)", body, re.S | re.M):
        q = m.group(1).strip()
        a = re.sub(r"\s+", " ", m.group(2)).strip()[:600]
        if q.endswith("?"):
            ents.append({"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}})
    return ents



# --- Ad slots -----------------------------------------------------------------
# The containers exist on every page from today, but they are empty and hidden
# until a network is approved. When one is, add class="ads-on" to <body> in the
# template below and the slots become visible with their height already reserved,
# so nothing jumps when a creative loads. Wirdi deliberately has no slots at all:
# its privacy page promises the site carries no advertising, permanently.
def ad_code(slot):
    """Network code for a slot from site.json ads, wrapped so the guard can police it."""
    code = (site.get("ads") or {}).get(slot) or ""
    if not code.strip():
        return ""
    return code


def inject_ad_slots(html):
    """Show the three ad slots, each wrapped so the guard can police the network's tiles."""
    if 'class="ad-slot' in html:
        return html
    ads = CONFIG.get("ads") or {}
    if any((ads.get(k) or "").strip() for k in ("top", "mid", "bottom")):
        html = html.replace("<body>", '<body class="ads-on">', 1)

    def box(cls, name):
        return ('<div class="ad-slot %s" data-slot="%s">%s</div>'
                % (cls, name, ad_slot(name)))

    html = html.replace('<main id="main" class="wrap">',
                        '<main id="main" class="wrap">' + box("ad-slot-top", "top"), 1)
    ends = [m.end() for m in re.finditer(r"</h2>", html)]
    if len(ends) >= 2:
        i = ends[1]
        html = html[:i] + box("ad-slot-mid", "mid") + html[i:]
    html = html.replace('<footer class="site">',
                        box("ad-slot-bottom", "bottom") + '<footer class="site">', 1)
    return html


def main():
    pages = []
    for fn in sorted(os.listdir(CONTENT)):
        if not fn.endswith(".md"):
            continue
        meta, body = parse(os.path.join(CONTENT, fn))
        meta["_body"] = body
        pages.append(meta)

    # Only publish what is due: an article carries a date and an optional time
    # (HH:MM, site timezone = UTC). Anything later than now stays queued.
    _now = datetime.now(timezone.utc)
    _today = _now.date().isoformat()
    _now_hm = _now.strftime("%H:%M")

    def _due(p):
        if p.get("layout") != "article":
            return True
        d = (p.get("date") or "")[:10]
        if not d:
            return True
        if d < _today:
            return True
        if d > _today:
            return False
        t = (p.get("time") or "00:00")[:5]
        return t <= _now_hm

    pages = [p for p in pages if _due(p)]
    # Remove pages that are no longer due (a queued post that was built early).
    _due = {p["slug"] for p in pages}
    for _p in [p for p in pages]:
        pass
    for _fn in sorted(os.listdir(CONTENT)):
        if not _fn.endswith(".md"):
            continue
        _meta, _ = parse(os.path.join(CONTENT, _fn))
        _slug = _meta.get("slug")
        if _slug and _slug not in _due:
            _d = os.path.join(OUT, _slug)
            if os.path.isdir(_d) and _slug not in ("", "index"):
                import shutil
                shutil.rmtree(_d)
                print("removed queued page", _slug)

    for meta in pages:
        outdir = OUT if meta["slug"] == "index" else os.path.join(OUT, meta["slug"])
        os.makedirs(outdir, exist_ok=True)
        htmlout = inject_ad_slots(render(meta, meta["_body"], pages))
        if meta.get("slug") == "index":
            _arts = sorted([p for p in pages if p.get("layout") == "article"],
                           key=lambda p: p.get("date", ""), reverse=True)
            if _arts:
                _lg = (meta.get("lang") or CONFIG.get("default_lang") or "ar")[:2]
                _lab = {"ar": "كل المقالات", "fr": "Tous les articles",
                        "es": "Todos los artículos"}.get(_lg, "All articles")
                _li = "".join('<li><a href="%s">%s</a></li>' % (url_for(p), esc(p["title"]))
                              for p in _arts)
                htmlout = htmlout.replace(
                    "</article>",
                    '<section class="all-articles"><h2>%s</h2><ul>%s</ul></section></article>'
                    % (_lab, _li), 1)
        with open(os.path.join(outdir, "index.html"), "w", encoding="utf-8") as f:
            f.write(htmlout)

    base = CONFIG["base_url"].rstrip("/")
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        if p.get("noindex") == "yes":
            continue
        lm = p.get("updated") or p.get("date") or today
        sm.append(f"<url><loc>{url_for(p)}</loc><lastmod>{lm}</lastmod>"
                  f"<changefreq>{p.get('changefreq', 'weekly')}</changefreq>"
                  f"<priority>{p.get('priority', '0.7')}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))

    robots = f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n"
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(robots)

    arts = sorted([p for p in pages if p["layout"] == "article"], key=lambda p: p.get("date", ""), reverse=True)[:20]
    items = []
    for p in arts:
        items.append(f"<item><title>{esc(p['title'])}</title><link>{url_for(p)}</link>"
                     f"<guid>{url_for(p)}</guid><pubDate>{p.get('date', '')}</pubDate>"
                     f"<description>{esc(p.get('description', ''))}</description></item>")
    feed = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f'<title>{esc(CONFIG["name"])}</title><link>{base}/</link>'
            f'<description>{esc(CONFIG["tagline"])}</description>'
            f'<language>{CONFIG["default_lang"]}</language>{"".join(items)}</channel></rss>')
    open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8").write(feed)

    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    n404 = CONFIG.get("notfound")
    if n404:
        n404 = rebase(n404, CONFIG["base_url"].rstrip("/"))
        open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(n404)
    print(f"built {len(pages)} pages -> {OUT}")


if __name__ == "__main__":
    main()
