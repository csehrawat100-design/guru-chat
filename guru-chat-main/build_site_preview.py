"""Builds ../guru-chat-site-preview.html: every public page (Hindi + English) in ONE file with hash navigation,
so the website can be looked at without running the server. Set APP_URL to wherever the chat UI is hosted."""
import base64, io, os, re, sys
os.environ["SITE_URL"] = "https://example.com"
from pathlib import Path
from PIL import Image
import seo_site as s

APP_URL = sys.argv[1] if len(sys.argv) > 1 else "#home"
ROOT = Path(__file__).parent

def data_uri(gid):
    f = ROOT / s.photo_url(gid)[1:]
    im = Image.open(f).convert("RGB"); im.thumbnail((440, 440))
    b = io.BytesIO(); im.save(b, "JPEG", quality=76, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

def conv(href):
    if href.startswith(("http", "#", "mailto")) or href.startswith("/static/") or href.startswith("/sitemap"): return href
    if href.startswith("/app"):
        frag = href.split("#")[1] if "#" in href else "home"
        return APP_URL.split("#")[0] + "#" + frag
    en = href == "/en" or href.startswith("/en/")
    p = (href[3:] if en else href).split("#")[0].split("?")[0].strip("/")
    return "#" + ("en-" if en else "") + ("home" if p == "" else p.replace("/", "-"))

def name(lang, path):
    p = path.strip("/").replace("/", "-") or "home"
    return ("en-" if lang == "en" else "") + p

sections, css = [], (ROOT / "static" / "site.css").read_text(encoding="utf-8")
for lang in s.LANGS:
    for path in s.all_paths():
        h = s.render(lang, path)
        title = re.search(r"<title>(.*?)</title>", h, re.S).group(1)
        body = re.search(r"<body[^>]*>(.*)</body>", h, re.S).group(1)
        body = re.sub(r'href="([^"]+)"', lambda m: 'href="' + conv(m.group(1)) + '"', body)
        body = re.sub(r'<img src="/static/img/gurus/([a-z]+)\.\w+"', r'<img data-g="\1"', body)
        sections.append(f'<div class="pg" id="p-{name(lang, path)}" data-title="{title}" lang="{lang}" hidden>{body}</div>')

imgs = {g: data_uri(g) for g in s.ORDER if s.photo_url(g)}
fonts = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Hind:wght@400;500;600&family=Tiro+Devanagari+Hindi&display=swap" rel="stylesheet">'
js = "const M=" + str(imgs).replace("'", '"') + """;
document.querySelectorAll('img[data-g]').forEach(i=>{i.src=M[i.dataset.g]});
function show(){const id=location.hash.slice(1)||'home';const s=document.getElementById('p-'+id)||document.getElementById('p-home');
document.querySelectorAll('.pg').forEach(x=>{x.hidden=x!==s});document.title=s.dataset.title;document.documentElement.lang=s.lang;window.scrollTo(0,0)}
addEventListener('hashchange',show);show();"""
out = f"""<!DOCTYPE html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Guru Chat</title>{fonts}<style>{css}
.pg[hidden]{{display:none}}.demo-banner{{padding:6px 14px;text-align:center;font-size:13px;background:#ffc94d;color:#1b1200}}</style></head>
<body><div class="demo-banner">Website preview. In the real site each page is its own crawlable URL with SEO tags, schema and a sitemap.</div>
{''.join(sections)}<script>{js}</script></body></html>"""
dest = ROOT.parent / "guru-chat-site-preview.html"
dest.write_text(out, encoding="utf-8"); print("wrote", dest, len(out) // 1024, "KB")
