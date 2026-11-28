"""Builds ../guru-chat-preview.html: the real UI (index.html + style.css + app.js) inlined into one file
with demo data and canned replies, so it can be viewed without running the backend."""
import ast, base64, io, json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).parent
S = ROOT / "static"
tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))

def literal(name):
    for n in tree.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name:
            return ast.literal_eval(n.value)

GURUS, META = literal("GURUS"), literal("META")

def data_uri(gid):
    for ext in ("jpg", "jpeg", "png", "webp"):
        f = S / "img" / "gurus" / f"{gid}.{ext}"
        if f.exists():
            im = Image.open(f).convert("RGB"); im.thumbnail((520, 520))
            b = io.BytesIO(); im.save(b, "JPEG", quality=78, optimize=True)
            return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return None

demo = [{"id": k, "photo": data_uri(k), **{f: v[f] for f in ("name", "initials", "greeting", "tagline")}, **META[k]}
        for k, v in GURUS.items()]
demo_js = "window.DEMO=" + json.dumps({"gurus": demo}, ensure_ascii=False).replace("</", "<\\/") + ";"

html = (S / "app.html").read_text(encoding="utf-8")
html = html.replace('<link rel="stylesheet" href="/static/style.css">', "<style>\n" + (S / "style.css").read_text(encoding="utf-8") + "\n</style>")
html = html.replace('<script src="/static/app.js"></script>', "<script>" + demo_js + "</script>\n<script>\n" + (S / "app.js").read_text(encoding="utf-8").replace("</", "<\\/") + "\n</script>")
html = html.replace("<body>", '<body>\n<div class="demo-banner">UI preview with demo replies. The real app connects to Groq for live answers.</div>', 1)
out = ROOT.parent / "guru-chat-preview.html"
out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({len(html)//1024} KB)")
