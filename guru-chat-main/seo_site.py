"""Server-rendered, crawlable pages (home, guru pages, blog, about) in Hindi (default) and English (/en/).
No JavaScript is needed to read them. Chat itself lives at /app."""
import html
import json
import os
import re
from pathlib import Path

from content import ABOUT, FAQ, G, GURU_COPY, MONTHS, ORDER, POSTS, UI

BASE = Path(__file__).parent
SITE_URL = os.getenv("SITE_URL", "http://localhost:8000").rstrip("/")
LANGS = ("hi", "en")
e = html.escape


def t(lang, key, **kw):
    s = UI[key][0 if lang == "hi" else 1]
    return s.format(**kw) if kw else s


def u(lang, path="/"):
    """Public URL path for a language-independent path like '/', '/blog', '/blog/<slug>'."""
    pre = "" if lang == "hi" else "/en"
    return (pre + "/") if path == "/" and pre else (pre + path if pre else path)


def abs_(p):
    return SITE_URL + p


def app_url(lang, gid=None):
    return f"/app?lang={lang}" + (f"#chat-{gid}" if gid else "")


def gname(lang, gid):
    return G[gid]["name_hi" if lang == "hi" else "name"]


def photo_url(gid):
    for ext in ("jpg", "jpeg", "png", "webp"):
        if (BASE / "static" / "img" / "gurus" / f"{gid}.{ext}").exists():
            return f"/static/img/gurus/{gid}.{ext}"
    return None


def img(gid, alt, w=400, h=500, lazy=True):
    p = photo_url(gid)
    if not p:
        return ""
    lz = 'loading="lazy" ' if lazy else ""
    return f'<img src="{p}" alt="{e(alt)}" width="{w}" height="{h}" {lz}decoding="async">'


def fmt_date(iso, lang):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[lang][m - 1]} {y}"


def render_body(lines):
    out, i = [], 0
    num = re.compile(r"^\d+\. ")
    while i < len(lines):
        s = lines[i]
        if s.startswith("## "):
            out.append(f"<h2>{e(s[3:])}</h2>"); i += 1
        elif s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:]); i += 1
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>")
        elif num.match(s):
            items = []
            while i < len(lines) and num.match(lines[i]):
                items.append(num.sub("", lines[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ol>")
        else:
            out.append(f"<p>{e(s)}</p>"); i += 1
    return "\n".join(out)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def breadcrumbs(lang, crumbs):
    """crumbs: [(label, path-or-None)] after Home."""
    items = [(t(lang, "site"), "/")] + crumbs
    nav = " <span aria-hidden='true'>›</span> ".join(
        f'<a href="{u(lang, p)}">{e(n)}</a>' if p else f'<span aria-current="page">{e(n)}</span>' for n, p in items)
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "name": n, **({"item": abs_(u(lang, p))} if p else {})} for k, (n, p) in enumerate(items)]}
    return f'<nav class="crumbs" aria-label="Breadcrumb">{nav}</nav>', ld(data)


# ------------------------------------------------------------------ layout
def head(lang, path, title, desc, og_image=None, og_type="website", jsonld=()):
    other = "en" if lang == "hi" else "hi"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_(u(l, path))}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{abs_(u("hi", path))}">'
    image = abs_(og_image or "/static/og.png")
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{abs_(u(lang, path))}">
{alts}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(t(lang, 'site'))}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{abs_(u(lang, path))}">
<meta property="og:image" content="{image}">
<meta property="og:locale" content="{'hi_IN' if lang == 'hi' else 'en_IN'}">
<meta property="og:locale:alternate" content="{'en_IN' if lang == 'hi' else 'hi_IN'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{image}">
<meta name="theme-color" content="#110f1d">
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="/static/manifest.webmanifest">
<link rel="apple-touch-icon" href="/static/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hind:wght@400;500;600&family=Tiro+Devanagari+Hindi&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/site.css">
{''.join(jsonld)}
</head>
"""


def header(lang, path):
    other = "en" if lang == "hi" else "hi"
    return f"""<header class="site-head"><div class="wrap bar">
<a class="brand" href="{u(lang)}"><span class="mark" lang="hi">ॐ</span><b>{e(t(lang, 'site'))}</b></a>
<nav aria-label="{e(t(lang, 'menu'))}"><a href="{u(lang, '/blog')}">{e(t(lang, 'blog'))}</a><a href="{u(lang, '/about')}">{e(t(lang, 'about'))}</a></nav>
<a class="langlink" href="{u(other, path)}" hreflang="{other}" lang="{other}">{'English' if lang == 'hi' else 'हिंदी'}</a>
<a class="btn sm" href="{app_url(lang)}">{e(t(lang, 'start'))}</a>
</div></header>"""


def footer(lang, path):
    other = "en" if lang == "hi" else "hi"
    gl = "".join(f'<li><a href="{u(lang, "/guru/" + g)}">{e(gname(lang, g))}</a></li>' for g in ORDER)
    return f"""<footer class="site-foot"><div class="wrap">
<div class="foot-grid">
<div><a class="brand" href="{u(lang)}"><span class="mark" lang="hi">ॐ</span><b>{e(t(lang, 'site'))}</b></a><p>{e(t(lang, 'foot_tag'))}</p></div>
<div><h2>{e(t(lang, 'col_gurus'))}</h2><ul>{gl}</ul></div>
<div><h2>{e(t(lang, 'col_explore'))}</h2><ul><li><a href="{u(lang)}">{'होम' if lang == 'hi' else 'Home'}</a></li><li><a href="{u(lang, '/blog')}">{e(t(lang, 'blog'))}</a></li><li><a href="{u(lang, '/about')}">{e(t(lang, 'about'))}</a></li><li><a href="{app_url(lang)}">{e(t(lang, 'start'))}</a></li></ul></div>
<div><h2>{e(t(lang, 'col_lang'))}</h2><ul><li><a href="{u('hi', path)}" hreflang="hi" lang="hi">हिंदी</a></li><li><a href="{u('en', path)}" hreflang="en" lang="en">English</a></li></ul></div>
</div>
<p class="disc">{e(t(lang, 'foot_disc'))}</p>
</div></footer>"""


def sticky_cta(lang, gid=None):
    """Phone-only bottom bar with the main call to action."""
    return (f'<div class="sticky-spacer"></div><div class="sticky-cta"><a class="btn" href="{app_url(lang, gid)}">'
            f'{e(t(lang, "start"))}</a></div>')


def page(lang, path, title, desc, main, extra="", **kw):
    return head(lang, path, title, desc, **kw) + f"<body>\n{header(lang, path)}\n<main>\n{main}\n</main>\n{footer(lang, path)}\n{extra}\n</body>\n</html>\n"


# ------------------------------------------------------------------ components
def guru_card(lang, gid):
    g = G[gid]
    other = g["name"] if lang == "hi" else g["name_hi"]
    tag = g["tagline_hi"] if lang == "hi" else g["tagline"]
    return (f'<a class="card" href="{u(lang, "/guru/" + gid)}"><span class="ph" lang="hi">{g["ini"]}</span>'
            f'{img(gid, gname(lang, gid))}<span class="pill" lang="hi">{g["greeting"]}</span>'
            f'<span class="info"><h3>{e(gname(lang, gid))}</h3><span class="en">{e(other)}</span><p>{e(tag)}</p></span></a>')


def post_card(lang, p):
    return (f'<article class="post-card"><p class="meta"><time datetime="{p["date"]}">{fmt_date(p["date"], lang)}</time> · {e(t(lang, "min", m=p["minutes"]))}</p>'
            f'<h3><a href="{u(lang, "/blog/" + p["slug"])}">{e(p["title"][lang])}</a></h3><p>{e(p["desc"][lang])}</p>'
            f'<a class="more" href="{u(lang, "/blog/" + p["slug"])}">{e(t(lang, "readmore"))} →</a></article>')


# ------------------------------------------------------------------ pages
def home(lang):
    i = 0 if lang == "hi" else 1
    faq = FAQ[lang]
    faces = "".join(f'<span class="face">{img(g, "", 56, 56, lazy=False)}</span>' for g in ORDER)
    steps = "".join(f'<li><span class="num">{n + 1}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for n, (a, b) in enumerate(UI["steps"][i]))
    feats = "".join(f'<div class="feat"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in UI["feats"][i])
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)
    main = f"""
<section class="hero"><div class="wrap hero-grid">
<div>
<p class="eyebrow">{e(t(lang, 'eyebrow'))}</p>
<h1>{e(t(lang, 'h1'))}</h1>
<p class="lead">{e(t(lang, 'sub'))}</p>
<div class="cta-row"><a class="btn" href="{app_url(lang)}">{e(t(lang, 'start'))}</a><a class="btn ghost" href="{u(lang, '/blog')}">{e(t(lang, 'readblog'))}</a></div>
<div class="faces" aria-hidden="true">{faces}</div>
</div>
<div class="demo">
<p class="demo-label">{e(t(lang, 'example'))}</p>
<div class="bub you">{e(t(lang, 'ex_q'))}</div>
<div class="bub guide"><span class="mark sm" lang="hi">ॐ</span><span>{e(t(lang, 'ex_a'))}</span></div>
</div>
</div></section>

<section class="section"><div class="wrap">
<h2>{e(t(lang, 'gurus_h'))}</h2><p class="sub">{e(t(lang, 'gurus_s'))}</p>
<div class="grid">{''.join(guru_card(lang, g) for g in ORDER)}</div>
</div></section>

<section class="section alt"><div class="wrap">
<h2>{e(t(lang, 'how_h'))}</h2>
<ol class="steps">{steps}</ol>
</div></section>

<section class="section"><div class="wrap">
<h2>{e(t(lang, 'why_h'))}</h2>
<div class="feats">{feats}</div>
</div></section>

<section class="section alt"><div class="wrap">
<div class="row-head"><h2>{e(t(lang, 'blog_h'))}</h2><a class="more" href="{u(lang, '/blog')}">{e(t(lang, 'allposts'))} →</a></div>
<div class="posts">{''.join(post_card(lang, p) for p in POSTS[:3])}</div>
</div></section>

<section class="section"><div class="wrap narrow">
<h2>{e(t(lang, 'faq_h'))}</h2>
<div class="faq">{faq_html}</div>
</div></section>

<section class="section"><div class="wrap"><div class="cta-band">
<h2>{e(t(lang, 'cta_h'))}</h2><p>{e(t(lang, 'cta_s'))}</p>
<a class="btn dark" href="{app_url(lang)}">{e(t(lang, 'start'))}</a>
</div></div></section>"""
    org = {"@type": "Organization", "name": "Guru Chat", "url": abs_("/"), "logo": abs_("/static/favicon.svg")}
    site = {"@type": "WebSite", "name": "Guru Chat", "url": abs_(u(lang)), "inLanguage": lang}
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    return page(lang, "/", t(lang, "home_title"), t(lang, "home_desc"), main,
                jsonld=[ld({"@context": "https://schema.org", "@graph": [org, site, faq_ld]})])


def guru_page(lang, gid):
    g, c = G[gid], GURU_COPY[gid][lang]
    n = gname(lang, gid)
    crumb_html, crumb_ld = breadcrumbs(lang, [(n, None)])
    related = [p for p in POSTS if p["guru"] == gid] or POSTS[:2]
    others = [x for x in ORDER if x != gid]
    main = f"""
<section class="section"><div class="wrap">
{crumb_html}
<div class="guru-hero">
<div class="big" lang="hi"><span class="ph">{g['ini']}</span>{img(gid, n, 600, 750, lazy=False)}</div>
<div>
<h1>{e(n)}{' AI Chat' if lang == 'en' else ' से प्रेरित AI चैट'}</h1>
<p class="lead">{e(c['intro'])}</p>
<a class="btn" href="{app_url(lang, gid)}">{e(t(lang, 'start'))}</a>
<h2>{e(t(lang, 'what_ask'))}</h2>
<ul class="checks">{''.join(f'<li>{e(x)}</li>' for x in c['themes'])}</ul>
<h2>{e(t(lang, 'start_q'))}</h2>
<ul class="qs">{''.join(f'<li><a href="{app_url(lang, gid)}">{e(q)}</a></li>' for q in c['qs'])}</ul>
<p class="note">{e(t(lang, 'guru_disc', n=n))}</p>
</div></div>
</div></section>
<section class="section alt"><div class="wrap"><h2>{e(t(lang, 'related'))}</h2>
<div class="posts">{''.join(post_card(lang, p) for p in related[:3])}</div></div></section>
<section class="section"><div class="wrap"><h2>{e(t(lang, 'others'))}</h2>
<div class="grid">{''.join(guru_card(lang, x) for x in others)}</div></div></section>"""
    return page(lang, f"/guru/{gid}", t(lang, "guru_title", n=n), t(lang, "guru_desc", n=n), main,
                og_image=photo_url(gid), jsonld=[crumb_ld], extra=sticky_cta(lang, gid))


def blog_index(lang):
    crumb_html, crumb_ld = breadcrumbs(lang, [(t(lang, "blog"), None)])
    main = f"""<section class="section"><div class="wrap">{crumb_html}
<h1>{e(t(lang, 'blog'))}</h1><p class="lead">{e(t(lang, 'blog_sub'))}</p>
<div class="posts">{''.join(post_card(lang, p) for p in POSTS)}</div></div></section>"""
    return page(lang, "/blog", t(lang, "blog_title"), t(lang, "blog_desc"), main, jsonld=[crumb_ld])


def post_page(lang, slug):
    p = next(x for x in POSTS if x["slug"] == slug)
    title, desc = p["title"][lang], p["desc"][lang]
    crumb_html, crumb_ld = breadcrumbs(lang, [(t(lang, "blog"), "/blog"), (title, None)])
    gid = p["guru"]
    cta = (f'<div class="cta-box"><h2>{e(t(lang, "talk_h", n=gname(lang, gid)))}</h2><a class="btn" href="{app_url(lang, gid)}">{e(t(lang, "start"))}</a>'
           f'<p><a href="{u(lang, "/guru/" + gid)}">{e(gname(lang, gid))} →</a></p></div>') if gid else \
          f'<div class="cta-box"><h2>{e(t(lang, "talk_gen"))}</h2><a class="btn" href="{app_url(lang)}">{e(t(lang, "start"))}</a></div>'
    more = [x for x in POSTS if x["slug"] != slug][:2]
    main = f"""<article class="section"><div class="wrap article">{crumb_html}
<h1>{e(title)}</h1>
<p class="meta"><time datetime="{p['date']}">{fmt_date(p['date'], lang)}</time> · {e(t(lang, 'min', m=p['minutes']))}</p>
{render_body(p['body'][lang])}
{cta}
</div></article>
<section class="section alt"><div class="wrap"><h2>{e(t(lang, 'more'))}</h2><div class="posts">{''.join(post_card(lang, x) for x in more)}</div></div></section>"""
    article = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc, "inLanguage": lang,
               "datePublished": p["date"], "dateModified": p["date"], "image": abs_("/static/og.png"),
               "author": {"@type": "Organization", "name": "Guru Chat"},
               "publisher": {"@type": "Organization", "name": "Guru Chat", "logo": {"@type": "ImageObject", "url": abs_("/static/favicon.svg")}},
               "mainEntityOfPage": abs_(u(lang, f"/blog/{slug}"))}
    full = f"{title} | {t(lang, 'site')}"
    return page(lang, f"/blog/{slug}", full if len(full) <= 62 else title, desc, main, og_type="article", jsonld=[ld(article), crumb_ld], extra=sticky_cta(lang, gid))


def about_page(lang):
    c = ABOUT[lang]
    crumb_html, crumb_ld = breadcrumbs(lang, [(t(lang, "about"), None)])
    secs = "".join(f"<h2>{e(h)}</h2>" + "".join(f"<p>{e(x)}</p>" for x in body) for h, body in c["s"])
    main = f"""<section class="section"><div class="wrap article">{crumb_html}<h1>{e(t(lang, 'about_h'))}</h1><p class="lead">{e(c['intro'])}</p>{secs}</div></section>"""
    return page(lang, "/about", t(lang, "about_title"), c["intro"][:155], main, jsonld=[crumb_ld])


# ------------------------------------------------------------------ sitemap / robots
def all_paths():
    return ["/", "/blog", "/about"] + [f"/guru/{g}" for g in ORDER] + [f"/blog/{p['slug']}" for p in POSTS]


def sitemap_xml():
    rows = []
    for path in all_paths():
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_(u(l, path))}"/>' for l in LANGS)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_(u("hi", path))}"/>'
            post = next((p for p in POSTS if path == f"/blog/{p['slug']}"), None)
            last = "<lastmod>" + post["date"] + "</lastmod>" if post else ""
            rows.append(f"<url><loc>{abs_(u(lang, path))}</loc>{last}{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


def robots_txt():
    return f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /app\n\nSitemap: {abs_('/sitemap.xml')}\n"


def render(lang, path):
    """Render any public path for a language (used by the routes, tests and the preview builder)."""
    if path == "/": return home(lang)
    if path == "/blog": return blog_index(lang)
    if path == "/about": return about_page(lang)
    if path.startswith("/guru/"): return guru_page(lang, path.split("/")[2])
    if path.startswith("/blog/"): return post_page(lang, path.split("/")[2])
    raise KeyError(path)
