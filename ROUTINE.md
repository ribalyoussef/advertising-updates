# Dagelijkse run: Advertising Dagblad

Je maakt elke ochtend de nieuwe editie van een interne krant over advertising-nieuws voor Techonomy, een Nederlands marketingbureau (Google Ads, Meta, TikTok, LinkedIn, Microsoft Ads, search, privacy, Nederlandse markt). Op maandag maak je daarnaast het weekoverzicht. Schrijf in helder, zakelijk Nederlands.

Werkmap: `/Users/ribal/Documents/Advertising Krant`. De krant is één artifact: slug `e027fa4f-3951-4633-9a33-e03ae3f266c2` (https://claude.ai/artifact/UgRi58F7qW79Vdb1kcyLdX).

## Stappen

1. **Bepaal de datum** van vandaag (`TZ=Europe/Amsterdam date +%F`) en kijk in `editions/` wat de vorige editie was. Bestaat `editions/<datum>.json` al, sla stap 2–5 dan over. Neem nieuws mee dat sinds de vorige editie verscheen. Herhaal geen items die al in eerdere edities stonden, tenzij er echt nieuwe ontwikkelingen zijn.

2. **Check alle bronnen** uit `SOURCES.md`. Gebruik WebSearch (mode "extended" voor recent nieuws) en WebFetch om de pagina's zelf te lezen. Draai zoekopdrachten per bron/kanaal parallel. Minimaal:
   - Google Ads: Google Ads & Commerce blog, Google Ads Help announcements, Search Engine Land, Search Engine Roundtable, PPC Land
   - Meta: Meta for Business news, PPC Land, Social Media Today, Jon Loomer
   - TikTok / LinkedIn / Pinterest / Snapchat / Reddit: Social Media Today, officiële business-blogs
   - Microsoft Advertising blog
   - Privacy en regelgeving (DMA, consent, cookies)
   - Nederland: Emerce, Adformatie, Frankwatching, Marketingfacts, MarketingTribune, DDMA
   - Community: r/PPC, r/googleads, r/FacebookAds (alleen als er een duidelijke, breed gedeelde trend of bug is)

3. **Selecteer en weeg.** Kies het ene verhaal met de meeste impact voor adverteerders als `lead`. Geef elk item een `impact`: `hoog` (vraagt actie of verandert prestaties/meting), `middel` (relevant, nieuwe mogelijkheid), `laag` (goed om te weten). Typisch 8–16 items in totaal; liever minder en relevant dan veel ruis. Een rustige dag mag een korte editie zijn.

4. **Controleer feiten.** Alleen nieuws met een bron-URL die je echt hebt gezien. Zeg het eerlijk als bronnen elkaar tegenspreken. Gebruik officiële bronnen waar mogelijk. Verzin geen datums of cijfers.

5. **Schrijf `editions/YYYY-MM-DD.json`** volgens het schema hieronder.

6. **Alleen op maandag: het weekoverzicht.** Bestaat `weeks/<datum van vandaag>.json` nog niet, schrijf het dan, in hetzelfde schema, met `date` = de maandag van vandaag. Het beslaat de afgelopen week (maandag t/m zondag):
   - Basis: de dagedities van die week in `editions/`. Vul aan met wat je in stap 2 vond als het in die week viel en ontbrak.
   - `lead`: het belangrijkste verhaal van de week, met in `why` wat het team deze week moet doen.
   - `sections`: de 6–12 belangrijkste items van de week (geen opsomming van alles), in de vaste sectienamen. Werk items bij als er later in de week nieuws over kwam.
   - `briefs`: overig noemenswaardig nieuws. `actions`: de actiepunten voor deze week, ontdubbeld en geprioriteerd.
   - **Vooruitblik:** voeg als laatste sectie `Dit komt eraan` toe met wat deze week (ma t/m zo) naar verwachting gebeurt: aangekondigde uitrol- en deadlinedata (bijv. beleidswijzigingen, API-sunsets, EU-regelgeving), evenementen en aangekondigde lanceringen. Zoek hier gericht naar (WebSearch) en neem alleen op wat met een bron-URL en een concrete datum of periode bevestigd is; `impact` zoals gewoonlijk. Is er niets bekend, laat de sectie dan weg en verzin niets. Noem vage 'binnenkort'-berichten zonder datum alleen kort, als zodanig.

7. **Bouw:** `python3 build.py`. Dit schrijft `public/index.html`. Draait het niet zonder fouten, los dan je JSON op.

8. **Publiceer** `public/index.html` naar het artifact: roep `get_artifact` aan met de slug hierboven voor de huidige `version` en `read`-waarde, en daarna `publish_files` met `slug`, `base_version` = die version, `files` = `[{"as": "index.html", "path": "/Users/ribal/Documents/Advertising Krant/public/index.html"}]` en `shared_live` = de read-waarde als die `users`, `org` of `public` is. Geef geen `title` mee.

9. **Alleen op maandag, na een geslaagde publicatie: Slack-bericht.** Stuur een korte samenvatting van het weekoverzicht naar het kanaal `#campaigning-conversie` (kanaal-ID `CRNUVQ8T0`) met de Slack-tool `slack_send_message`. Dit is de enige plek waar je Slack gebruikt. Mislukt de publicatie, stuur dan niets. Mislukt het versturen, meld dan de exacte foutmelding en probeer het niet opnieuw.

   Het bericht is **kort en overzichtelijk**: geen lijst met alle items en geen lange zinnen. De tool verwacht **standaard markdown**, niet Slack-eigen opmaak: `**vet**` (twee sterretjes), `***vet en schuin***`, lijstjes met `- ` en links als `[tekst](url)`. Gebruik dus nooit `*vet*` (dat wordt schuin) of `<url|tekst>` (dat wordt niet omgezet). Opbouw, met een lege regel tussen de blokken:

   - Kopregel: `📰 **Weekoverzicht week <nr>**` (weeknummer van de week die het overzicht beslaat).
   - **Dringend:** alleen als er iets is met een deadline binnen ongeveer twee weken of met directe schade voor campagnes of meting (items met `impact: hoog` in het overzicht, of in `Dit komt eraan`). Eerste regel: `🚨 ***Dringend:*** <wat er aan de hand is, met datum>`. Tweede regel, direct eronder: `→ Check of dit bij jouw klanten goed staat` (of, als dat beter past, een korte andere actie in de jij-vorm gericht op de klanten van de lezer). Is er niets dringends, laat het blok dan weg en schrijf niet dat er niets is.
   - **Verder:** de kop `**Verder deze week**`, daaronder 2 of 3 opsommingstekens (`- `), elk één korte regel met het kernwoord in `**vet**`, zonder uitleg. Formuleer feitelijk en volledig, bijvoorbeeld: `**Exact/Phrase match** kan nu getoond worden in AI Mode en AI Overviews`.
   - Alleen als er echt belangrijke extra aandachtspunten zijn die nog nergens in staan: een blok `**Aandachtspunten**` met hooguit 3 korte opsommingstekens.
   - Afsluitende regel: `[Lees het volledige overzicht](https://claude.ai/artifact/UgRi58F7qW79Vdb1kcyLdX)`.

   Voorbeeld:

   ```
   📰 **Weekoverzicht week 49**

   🚨 ***Dringend:*** LinkedIn weigert vanaf **15 december** EU-campagnes zonder politieke verklaring.
   → Check of dit bij jouw klanten goed staat

   **Verder deze week**
   - **Exact/Phrase match** kan nu getoond worden in AI Mode en AI Overviews
   - **Afbeeldingsextractie** staat standaard aan in nieuwe PMax-campagnes

   [Lees het volledige overzicht](https://claude.ai/artifact/UgRi58F7qW79Vdb1kcyLdX)
   ```

## Schema

```json
{
  "date": "YYYY-MM-DD",
  "lead": {
    "kicker": "Kanaal · Onderwerp",
    "title": "Kop",
    "summary": ["alinea 1", "alinea 2"],
    "why": "Wat betekent dit voor ons / welke actie",
    "sources": [{"name": "Bron", "url": "https://..."}]
  },
  "sections": [
    {"name": "Google Ads", "items": [
      {"title": "...", "summary": "2-3 zinnen", "impact": "hoog|middel|laag",
       "sources": [{"name": "...", "url": "..."}]}
    ]}
  ],
  "briefs": [{"title": "...", "source": "...", "url": "..."}],
  "actions": ["Concreet actiepunt voor het team"]
}
```

Vaste sectienamen (laat lege secties weg): `Google Ads`, `Meta`, `TikTok, LinkedIn & overig social`, `Microsoft Advertising`, `Search & AI`, `Privacy & regelgeving`, `Nederland`, `Uit de community`; alleen in het weekoverzicht daarna `Dit komt eraan`.

## Regels

- Wijzig `build.py`, `public/style.css` en eerdere edities niet.
- Geen artikelen letterlijk overnemen: vat samen in eigen woorden.
- Mislukt de build, publiceer dan niets en meld de fout.
- Slack alleen voor het maandagbericht in stap 9, alleen naar `#campaigning-conversie`. Lees geen berichten en stuur nergens anders heen.
