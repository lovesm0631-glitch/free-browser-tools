#!/usr/bin/env python3
"""Generate index.html (static cards + JSON-LD) from tools.json."""
import json, html, pathlib

root = pathlib.Path(__file__).parent
data = json.loads((root / "tools.json").read_text(encoding="utf-8"))
tools = data["tools"]

categories = []
for t in tools:
    if t["category"] not in categories:
        categories.append(t["category"])

def esc(s):
    return html.escape(s, quote=True)

cards_by_cat = {c: [] for c in categories}
for t in tools:
    pro = t.get("pro")
    pro_html = (
        f'<a class="pro" href="{esc(pro["url"])}" rel="nofollow">Pro {esc(pro["price"])}</a>'
        if pro else '<span class="pro free">Free</span>'
    )
    cards_by_cat[t["category"]].append(f"""
      <article class="card" data-name="{esc((t['name'] + ' ' + t['summary'] + ' ' + ' '.join(t['tags'])).lower())}">
        <h3><a href="{esc(t['url'])}">{esc(t['name'])}</a></h3>
        <p>{esc(t['summary'])}</p>
        <p class="free-line"><span class="label">Free</span> {esc(t['free'])}</p>
        <div class="actions">
          <a class="open" href="{esc(t['url'])}">Open tool</a>
          {pro_html}
        </div>
      </article>""")

sections = []
nav = []
for c in categories:
    anchor = c.lower().replace(" & ", "-").replace(" ", "-")
    nav.append(f'<a href="#{anchor}">{esc(c)}</a>')
    sections.append(f"""
    <section id="{anchor}">
      <h2>{esc(c)}</h2>
      <div class="grid">{''.join(cards_by_cat[c])}
      </div>
    </section>""")

item_list = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    "name": "Free Browser Tools",
    "description": data["description"],
    "itemListElement": [
        {
            "@type": "ListItem",
            "position": i + 1,
            "item": {
                "@type": "SoftwareApplication",
                "name": t["name"],
                "url": t["url"],
                "applicationCategory": "WebApplication",
                "operatingSystem": "Any (browser)",
                "description": t["summary"],
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            },
        }
        for i, t in enumerate(tools)
    ],
}

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free Browser Tools — no sign-up, no upload, 100% in your browser</title>
<meta name="description" content="{esc(data['description'])} Small tools for screenshots, PDFs, audio, GIFs, passport photos, time zones, subtitles, CSV files, i18n JSON and CSV translations, budgets and focus — each one runs on your device and never uploads your file.">
<meta name="robots" content="index,follow">
<meta property="og:title" content="Free Browser Tools">
<meta property="og:description" content="{esc(data['description'])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(data['homepage'])}">
<link rel="canonical" href="{esc(data['homepage'])}">
<script type="application/ld+json">
{json.dumps(item_list, ensure_ascii=False, indent=2)}
</script>
<style>
  :root {{
    --bg: #fbfbfa; --fg: #1c1c1a; --muted: #6b6b66; --line: #e6e6e1;
    --card: #ffffff; --accent: #1f6f4a; --chip: #f1f5f1;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg: #111312; --fg: #eceeea; --muted: #9aa19a; --line: #262a27;
             --card: #171a18; --accent: #6fd6a2; --chip: #1d221f; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--fg);
         font: 16px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
  .wrap {{ max-width: 1060px; margin: 0 auto; padding: 40px 20px 72px; }}
  header h1 {{ font-size: clamp(30px, 5vw, 44px); line-height: 1.12; margin: 0 0 12px; letter-spacing: -0.02em; }}
  header p.lead {{ font-size: 18px; color: var(--muted); margin: 0 0 18px; max-width: 62ch; }}
  .meta {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 26px; padding: 0; list-style: none; }}
  .meta li {{ background: var(--chip); color: var(--fg); border-radius: 999px; padding: 4px 11px; font-size: 13px; }}
  nav.toc {{ display: flex; flex-wrap: wrap; gap: 14px; padding: 14px 0; margin-bottom: 8px;
             border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); font-size: 14px; }}
  nav.toc a {{ color: var(--muted); text-decoration: none; }}
  nav.toc a:hover {{ color: var(--accent); }}
  input#q {{ width: 100%; margin: 22px 0 6px; padding: 11px 14px; font-size: 15px;
             border: 1px solid var(--line); border-radius: 10px; background: var(--card); color: var(--fg); }}
  section {{ margin-top: 40px; }}
  h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: 0.09em; color: var(--muted);
        margin: 0 0 14px; font-weight: 600; }}
  .grid {{ display: grid; gap: 14px; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px;
           padding: 18px 18px 14px; display: flex; flex-direction: column; }}
  .card h3 {{ margin: 0 0 8px; font-size: 17px; }}
  .card h3 a {{ color: var(--fg); text-decoration: none; }}
  .card h3 a:hover {{ color: var(--accent); }}
  .card p {{ margin: 0 0 10px; font-size: 14.5px; color: var(--muted); }}
  .card .free-line {{ font-size: 13.5px; color: var(--fg); }}
  .card .label {{ font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: var(--accent); margin-right: 4px; }}
  .actions {{ margin-top: auto; display: flex; gap: 10px; align-items: center; padding-top: 6px; }}
  .actions a {{ font-size: 13.5px; text-decoration: none; border-radius: 8px; padding: 6px 11px; }}
  .actions a.open {{ background: var(--accent); color: var(--bg); }}
  .actions a.pro {{ border: 1px solid var(--line); color: var(--muted); }}
  .actions .free {{ font-size: 12px; color: var(--muted); }}
  footer {{ margin-top: 56px; padding-top: 20px; border-top: 1px solid var(--line); color: var(--muted); font-size: 14px; }}
  .hidden {{ display: none; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Free browser tools</h1>
    <p class="lead">Small web tools that run entirely in your browser — no sign-up, no upload, no install. Your file stays on your device; the tool does the work and gets out of the way.</p>
    <ul class="meta">
      <li>100% client-side</li>
      <li>No account</li>
      <li>No upload</li>
      <li>One-time Pro, no subscription</li>
    </ul>
  </header>
  <nav class="toc">{''.join(nav)}</nav>
  <input id="q" type="search" placeholder="Filter tools — screenshot, PDF, subtitle, CSV, budget…" aria-label="Filter tools">
{''.join(sections)}
  <footer>
    <p>Every tool is a static page. Nothing is sent to a server; the only request a tool makes is an optional licence check when you paste a Pro key.</p>
    <p><a href="https://github.com/lovesm0631-glitch/free-browser-tools">Source and the full list on GitHub</a> · <a href="tools.json">tools.json</a> · <a href="https://hongsam0.gumroad.com">Store</a></p>
    <p><a href="https://bigideasdb.com/launchdb/launches/free-browser-tools?ref=badge" target="_blank" rel="noopener"><img src="https://bigideasdb.com/assets/launchdb/launchdb-badge.png" alt="Featured on LaunchDB" width="250" height="75"></a>
    <a href="https://letslaunch.today/product/free-browser-tools" target="_blank" rel="noopener"><img src="https://letslaunch.today/badge/free-browser-tools.svg" alt="Free Browser Tools on LetsLaunch" width="250" height="54"></a>
    <a href="https://startuprollcall.com/product/lovesm0631-glitch.github.io?utm_source=lovesm0631-glitch.github.io" target="_blank" rel="noopener"><img src="https://startuprollcall.com/badges/light.webp" alt="lovesm0631-glitch.github.io - Listed on Startup Rollcall" width="224" height="36" loading="lazy"></a>
    <a href="https://inventlist.com/sites/free-browser-tools"><picture><source media="(prefers-color-scheme: dark)" srcset="https://inventlist.com/sites/free-browser-tools/badge/listed?theme=dark"><img src="https://inventlist.com/sites/free-browser-tools/badge/listed" alt="Free Browser Tools on InventList" height="54"></picture></a></p>
  </footer>
</div>
<script>
  const q = document.getElementById('q');
  const cards = Array.from(document.querySelectorAll('.card'));
  q.addEventListener('input', () => {{
    const v = q.value.trim().toLowerCase();
    for (const c of cards) c.classList.toggle('hidden', v && !c.dataset.name.includes(v));
  }});
</script>
</body>
</html>
"""
(root / "index.html").write_text(page, encoding="utf-8")
print("wrote index.html", len(page), "bytes,", len(tools), "tools")
