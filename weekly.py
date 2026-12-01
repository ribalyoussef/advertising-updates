#!/usr/bin/env python3
"""Maakt het weekoverzicht uit editions/*.json en verstuurt het naar Slack.

Alleen standaardbibliotheek.
  python3 weekly.py --dry-run            # toon bericht, verstuur niets
  python3 weekly.py --date 2026-12-04    # week eindigend op die datum
  SLACK_WEBHOOK_URL=... python3 weekly.py  # verstuur naar Slack
Selectie: de leads van de week plus alle items met impact 'hoog' (ontdubbeld
op titel), aangevuld met 'middel' tot maximaal MAX_ITEMS.
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
EDITIONS = ROOT / "editions"
SITE = "https://advertentie-dagblad.vercel.app"
MAX_ITEMS = 10
MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
          "augustus", "september", "oktober", "november", "december"]


def nl(d):
    return f"{d.day} {MONTHS[d.month - 1]}"


def load_week(end):
    start = end - timedelta(days=6)
    eds = []
    for p in sorted(EDITIONS.glob("*.json")):
        d = date.fromisoformat(p.stem)
        if start <= d <= end:
            eds.append((d, json.loads(p.read_text(encoding="utf-8"))))
    return start, eds


def pick(eds):
    seen, leads, high, mid = set(), [], [], []

    def add(bucket, d, section, title, summary, srcs):
        key = title.lower().strip()
        if key in seen:
            return
        seen.add(key)
        url = srcs[0]["url"] if srcs else f"{SITE}/{d.isoformat()}"
        bucket.append({"date": d, "section": section, "title": title,
                       "summary": summary, "url": url})

    for d, ed in eds:
        lead = ed["lead"]
        s = lead.get("summary") or [""]
        add(leads, d, lead.get("kicker", ""), lead["title"], s[0], lead.get("sources", []))
        for sec in ed.get("sections", []):
            for it in sec["items"]:
                bucket = {"hoog": high, "middel": mid}.get(it.get("impact"))
                if bucket is not None:
                    add(bucket, d, sec["name"], it["title"], it["summary"], it.get("sources", []))
    picked = leads + high
    picked += mid[: max(0, MAX_ITEMS - len(picked))]
    return picked[: max(MAX_ITEMS, len(leads))]


def first_sentence(text, limit=180):
    s = text.split(". ")[0].strip()
    s = s if s.endswith(".") else s + "."
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"


def actions(eds):
    out = []
    for _, ed in eds:
        for a in ed.get("actions", []):
            if a not in out:
                out.append(a)
    return out[-5:]


def slack_payload(start, end, items, acts, n_eds):
    head = f"Weekoverzicht {nl(start)} – {nl(end)}"
    blocks = [
        {"type": "header", "text": {"type": "plain_text", "text": f"📰 {head}"}},
        {"type": "context", "elements": [{"type": "mrkdwn",
         "text": f"{n_eds} edities · {len(items)} belangrijkste items · <{SITE}|Het Advertentie Dagblad>"}]},
    ]
    for it in items:
        txt = (f"*<{it['url']}|{it['title']}>*\n_{it['section']} · {nl(it['date'])}_\n"
               f"{first_sentence(it['summary'])}")
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": txt[:2900]}})
    if acts:
        blocks.append({"type": "divider"})
        blocks.append({"type": "section", "text": {"type": "mrkdwn",
                       "text": "*Actiepunten*\n" + "\n".join(f"• {a}" for a in acts)[:2800]}})
    return {"text": head, "blocks": blocks[:50]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="einddatum van de week (YYYY-MM-DD), standaard vandaag")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    end = date.fromisoformat(a.date) if a.date else date.today()
    start, eds = load_week(end)
    if not eds:
        print("Geen edities in deze week; niets verstuurd.")
        return 0
    payload = slack_payload(start, end, pick(eds), actions(eds), len(eds))
    if a.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if not url:
        print("SLACK_WEBHOOK_URL ontbreekt.", file=sys.stderr)
        return 1
    req = urllib.request.Request(url, json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Slack:", r.status, r.read().decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
