#!/usr/bin/env python3
"""Bouwt de krant als één artifact-pagina: public/index.html.

Leest editions/*.json (dagedities) en weeks/*.json (weekoverzichten, datum = maandag).
Alle edities staan in één bestand; navigatie loopt via #hash (#e-2026-12-01, #w-2026-12-07, #archief).
Alleen standaardbibliotheek. Gebruik: python3 build.py
"""
import html
import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
EDITIONS = ROOT / "editions"
WEEKS = ROOT / "weeks"
PUBLIC = ROOT / "public"
TITLE = "Advertising Dagblad"
LOGO_SVG = (PUBLIC / "img" / "techonomy-logo.svg").read_text(encoding="utf-8")
CSS = (PUBLIC / "style.css").read_text(encoding="utf-8")

MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
          "augustus", "september", "oktober", "november", "december"]
DAYS = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
IMPACT_ORDER = {"hoog": 0, "middel": 1, "laag": 2}


def e(s):
    return html.escape(str(s), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def nl_date(iso):
    d = date.fromisoformat(iso)
    return f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year}"


def week_label(iso):
    """Weekoverzicht op maandag `iso` beslaat de week ervoor (ma t/m zo)."""
    end = date.fromisoformat(iso) - timedelta(days=1)
    start = end - timedelta(days=6)
    return f"week {start.isocalendar()[1]} · {start.day} {MONTHS[start.month - 1]} – {end.day} {MONTHS[end.month - 1]} {end.year}"


def sources(srcs):
    if not srcs:
        return ""
    links = "".join(
        f'<a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["name"])} ↗</a>' for s in srcs
    )
    return f'<div class="src">{links}</div>'


def impact_chip(level):
    level = level if level in IMPACT_ORDER else "laag"
    return f'<span class="chip chip-{level}">{level} impact</span>'


def render_edition(ed, vid, label, heading, prev_id, next_id):
    """Eén editie als verborgen view met id `vid`."""
    lead = ed["lead"]
    sections = ed.get("sections", [])
    all_items = [it for sec in sections for it in sec["items"]]
    n_high = sum(1 for it in all_items if it.get("impact") == "hoog")

    toc = "".join(
        f'<a href="#{vid}-{slug(sec["name"])}">{e(sec["name"])} <span>{len(sec["items"])}</span></a>'
        for sec in sections
    )

    lead_html = f"""
      <article class="card lead">
        <p class="kicker">Hoofdartikel · {e(lead["kicker"])}</p>
        <h2>{e(lead["title"])}</h2>
        {''.join(f'<p>{e(p)}</p>' for p in lead["summary"])}
        <div class="why"><h3>Wat betekent dit voor ons?</h3><p>{e(lead["why"])}</p></div>
        {sources(lead.get("sources", []))}
      </article>"""

    sections_html = ""
    for sec in sections:
        items = sorted(sec["items"], key=lambda it: IMPACT_ORDER.get(it.get("impact"), 2))
        cards = "".join(
            f"""
          <article class="card item item-{e(it.get('impact', 'laag'))}">
            {impact_chip(it.get("impact", "laag"))}
            <h4>{e(it["title"])}</h4>
            <p>{e(it["summary"])}</p>
            {sources(it.get("sources", []))}
          </article>"""
            for it in items
        )
        sections_html += f"""
      <section class="section" id="{vid}-{slug(sec["name"])}">
        <h3 class="section-title">{e(sec["name"])}</h3>
        <div class="grid">{cards}
        </div>
      </section>"""

    actions = "".join(f"<li>{e(a)}</li>" for a in ed.get("actions", []))
    briefs = "".join(
        f'<li><a href="{e(b["url"])}" target="_blank" rel="noopener">{e(b["title"])}</a><span>{e(b["source"])}</span></li>'
        for b in ed.get("briefs", [])
    )

    nav = []
    if prev_id:
        nav.append(f'<a href="#{prev_id}">← Vorige</a>')
    nav.append('<a href="#archief">Archief</a>')
    if next_id:
        nav.append(f'<a href="#{next_id}">Volgende →</a>')

    aside = f'<aside class="card actions"><h3>Actiepunten</h3><ol>{actions}</ol></aside>' if actions else ""
    return f"""
  <div class="view" id="{vid}" data-label="{e(label)}" data-heading="{e(heading)}">
    <div class="summary-bar">
      <span><strong>{len(all_items)}</strong> berichten</span>
      <span><strong>{n_high}</strong> met hoge impact</span>
      <nav class="toc">{toc}</nav>
    </div>
    <div class="top">{lead_html}{aside}
    </div>
    {sections_html}
    {f'<section class="section"><h3 class="section-title">Kort nieuws</h3><ul class="card briefs">{briefs}</ul></section>' if briefs else ''}
    <nav class="edition-nav">{''.join(nav)}</nav>
  </div>"""


def load(folder):
    return sorted(
        (json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")),
        key=lambda x: x["date"],
    )


def main():
    eds = load(EDITIONS)
    weeks = load(WEEKS) if WEEKS.exists() else []
    if not eds:
        raise SystemExit("Geen edities gevonden in editions/")

    views = []
    for i, ed in enumerate(eds):
        prev_id = f"e-{eds[i - 1]['date']}" if i > 0 else None
        next_id = f"e-{eds[i + 1]['date']}" if i + 1 < len(eds) else None
        views.append(render_edition(ed, f"e-{ed['date']}", f"Editie {i + 1}", nl_date(ed["date"]), prev_id, next_id))
    for i, wk in enumerate(weeks):
        prev_id = f"w-{weeks[i - 1]['date']}" if i > 0 else None
        next_id = f"w-{weeks[i + 1]['date']}" if i + 1 < len(weeks) else None
        views.append(render_edition(wk, f"w-{wk['date']}", "Weekoverzicht", f"Weekoverzicht {week_label(wk['date'])}", prev_id, next_id))

    rows = "".join(
        f'<li><a href="#w-{wk["date"]}"><span class="adate">Weekoverzicht {e(week_label(wk["date"]))}</span>'
        f'<span class="atitle">{e(wk["lead"]["title"])}</span></a></li>'
        for wk in reversed(weeks)
    )
    archive_weeks = f'<h3 class="section-title">Weekoverzichten</h3><ul class="card archive">{rows}</ul>' if weeks else ""
    rows = "".join(
        f'<li><a href="#e-{ed["date"]}"><span class="adate">{e(nl_date(ed["date"]))}</span>'
        f'<span class="atitle">{e(ed["lead"]["title"])}</span></a></li>'
        for ed in reversed(eds)
    )
    n = len(eds)
    views.append(f"""
  <div class="view" id="archief" data-label="{n} {'editie' if n == 1 else 'edities'}" data-heading="Archief">
    <section class="section archive-page">{archive_weeks}
      <h3 class="section-title">Dagedities</h3><ul class="card archive">{rows}</ul>
    </section>
  </div>""")

    latest = f"e-{eds[-1]['date']}"
    # Laatste weekoverzicht blijft als knop in de kop staan tot het volgende (maandag) verschijnt.
    week_link = (f'<a class="weekbtn" href="#w-{weeks[-1]["date"]}">Weekoverzicht '
                 f'week {(date.fromisoformat(weeks[-1]["date"]) - timedelta(days=7)).isocalendar()[1]} →</a>') if weeks else ""
    # shortcut: alle edities zitten in één HTML (~15 KB per editie); bij >1000 edities oude jaren afsplitsen.
    page = f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geom:wght@400;700;900&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<header class="masthead">
  <svg class="hexline" viewBox="0 0 600 300" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">
    <path class="ln" d="M-10 270 C 160 300, 340 230, 500 90"/>
    <path class="hx" transform="translate(475.6 64)" d="M48.8 17.07L48.8 27.55L48.78 34.81C48.78 37.6 47.26 40.16 44.81 41.5L42.45 42.79L27.89 50.81C25.6 52.07 22.82 52.07 20.53 50.81L3.97 41.68C1.53 40.34 0.02 37.78 0.02 34.99L0.02 22.47L0.01 17.34C0 14.57 1.5 12.01 3.93 10.66L9.73 7.43L20.92 1.26C23.21 0 25.99 0 28.29 1.26L44.85 10.39C47.28 11.73 48.8 14.29 48.8 17.07Z"/>
  </svg>
  <div class="wrap">
    <div class="brand-row">
      <a class="logo" href="#{latest}" aria-label="Techonomy">{LOGO_SVG}</a>
      <span class="meta" id="label"></span>
    </div>
    <h1><a href="#{latest}">Advertising <em>Dagblad</em></a></h1>
    <p class="date" id="heading"></p>
    <p class="tagline">Het belangrijkste nieuws over Google Ads, social advertising, search en privacy, elke ochtend samengevat. Op maandag ook het weekoverzicht.</p>
    <nav class="mainnav"><a href="#{latest}">Vandaag</a>{week_link}<a href="#archief">Archief</a></nav>
  </div>
</header>
<main class="wrap">
{''.join(views)}
</main>
<footer>
  <div class="wrap">Intern overzicht van Techonomy, automatisch samengesteld uit officiële platformblogs, Search Engine Land, Search Engine Roundtable, PPC Land, Social Media Today, Emerce, Adformatie en meer. Controleer altijd de bron voordat je handelt.</div>
</footer>
<script>
{{
  const LATEST = "{latest}";
  const show = () => {{
    const target = document.getElementById(location.hash.slice(1));
    const view = (target && target.closest(".view")) || document.getElementById(LATEST);
    for (const v of document.querySelectorAll(".view")) v.hidden = v !== view;
    document.getElementById("label").textContent = view.dataset.label;
    document.getElementById("heading").textContent = view.dataset.heading;
    if (target && target !== view) target.scrollIntoView();
    else window.scrollTo(0, 0);
  }};
  addEventListener("hashchange", show);
  show();
}}
</script>
</body>
</html>
"""
    (PUBLIC / "index.html").write_text(page, encoding="utf-8")
    print(f"Gebouwd: {len(eds)} editie(s), {len(weeks)} weekoverzicht(en), laatste {eds[-1]['date']}")


if __name__ == "__main__":
    main()
