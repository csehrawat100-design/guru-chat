# Guru Chat

A Hindi/English AI chat where visitors talk to five guides inspired by the public teachings of Premanand Maharaj,
Neem Karoli Baba, Dhirendra Krishna Shastri, Aniruddhacharya Maharaj and Sri Sri Ravi Shankar.
FastAPI + LangChain + Groq backend, a lightweight no-build frontend, and server-rendered SEO pages (landing, guru pages, blog).

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env          # add your GROQ_API_KEY (and SITE_URL for production)
uvicorn app:app --reload
```

Open http://localhost:8000 (website) and http://localhost:8000/app (chat app).

## What is where

| Path | Purpose |
|---|---|
| `app.py` | FastAPI server, guru prompts (`GURUS`, `BASE_PROMPT`), card data (`META`), chat API, page routes |
| `reply_utils.py` | Keeps replies short: trims cut-off sentences and runaway length |
| `seo_site.py` | Server-rendered pages, SEO tags, JSON-LD, sitemap.xml, robots.txt |
| `content.py` | Blog posts, FAQ, guru page copy, UI text for the website (Hindi + English) |
| `static/app.html`, `app.js`, `style.css` | The chat app (single page, Hindi/English switch, dark/light theme) |
| `static/site.css` | Styles for the website pages |
| `static/img/gurus/` | Guru photos named `premanand.jpg`, `neemkaroli.jpg`, `dhirendra.jpg`, `aniruddha.jpg`, `ravishankar.jpg` |
| `build_preview.py`, `build_site_preview.py` | Optional: build one-file previews (need `pip install Pillow`) |

## Routes

`/` and `/en/` home, `/guru/<id>`, `/blog`, `/blog/<slug>`, `/about` (Hindi; prefix `/en` for English),
`/app` chat app, `/api/gurus`, `/api/chat`, `/sitemap.xml`, `/robots.txt`.

## Common edits

- **Change a guru's personality or reply length:** `style`, `aim_words`, `max_words` in `GURUS` (`app.py`).
- **Change the first chat message:** `opening_hi` / `opening_en` in `META` (`app.py`).
- **Add a blog post:** append a dict to `POSTS` in `content.py`; it appears in the blog, sitemap and home page.
- **Model:** set `GROQ_MODEL` in `.env`. Reply length cap: `MAX_TOKENS`.

## Before going live

1. Set `SITE_URL` to your real domain, then submit `/sitemap.xml` in Google Search Console.
2. Add guru photos you have the right to use.
3. Have a Hindi reader review all Hindi text, and verify the factual lines on each guru page.
4. Confirm the helpline number (Tele-MANAS 14416) is still correct.
5. Add rate limiting before making the chat API public, so others cannot use up your Groq quota.
6. Keep the AI / not-affiliated notices. These are real people, and visitors should know the replies are AI-generated.
