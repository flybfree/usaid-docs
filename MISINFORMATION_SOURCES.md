# Mis/Disinformation Sources — USAID Documents Mirror

Derived from `index/summaries_full.jsonl` (204 documents), `index/graph.json` (668 nodes, 8,332 co-occurrence edges — co-occurrence, not causality), and direct reads of source documents. Model: inkling-2-mini. Generated 2026-12-01. **This is not a verified attribution ranking.** The corpus tracks effects and geographies better than blame; named sources are quoted from case studies and briefings, never scored.

## Named foreign-state actors

### 1. Russia — most-documented source
Documented in **FMI-engagement content** (`fmi-engagement-content-a-aid-e40fd4113259.pdf`) and the **Disinformation Primer** (`usaid-disinformation-primer-3-5-21-final-public-18db212f9db2.pdf`, 286 KB).

- Named as the primary foreign-state adversary in both documents. FMI: "Both the Government of Russia and the People's Republic of China have used disinformation tactics to misinform, change narratives, and accumulate further support for their foreign agendas." Primer: Russia focuses "primarily on information manipulation."
- In Africa: "Russian state-backed messengers" — false claims about U.S. public-health work (malaria, dengue); falsely accused USAID of being behind bioweapons labs (alongside DTRA); Nigeria paused some cooperation; Burkina Faso Ministry of Health publicly defended the U.S.G.
- Against the White Helmets (Syrian Civil Defense) during the Syrian civil war.
- In post-Soviet states: Ukraine, Moldova, and Georgia — "Kremlin influence is also felt in Ukraine, Moldova, and Georgia (and other post-Soviet states)"; "The goal of these campaigns is to weaken perceived Russian adversaries… ultimately making it possible for Russia to outcompete the United States and Europe.68."
- Georgia 2024: Russian-origin Meta accounts targeting protesters of the Foreign Agents Law (`meta-contacts-d6bef7792eda.pdf` — direct Meta contact, Richard Haselwood, DAI).
- Ukraine 2019: Zelenskyy's campaign machine built on social media and a fictional characterization; opponents couldn't match it.

### 2. China (People's Republic of China)
- FMI-engagement doc: *"The Hypocrisy and Facts of United States Foreign Aid,"* the PRC MFA (April 19, 2024), targeting USAID; posted on dozens of global social/messaging accounts; examples: Chinese Embassy in Zimbabwe on Twitter; Global Times op-ed.
- Primer: China "employs censorship and other forms of information control to suppress other viewpoints and control the narrative."

## Sources by geography / case study

### Africa
- Russia (as above) — most-documented source.
- Docs: `fmi-engagement-content-a-aid-e40fd4113259.pdf`; primer.

### Eastern Europe / Post-Soviet states (Ukraine, Moldova, Georgia, Belarus)
- Russia (primary).
- Docs: Moldova election-protection threads; `belarusian-independent-media-and-bigtech-briefing-paper-janu.pdf` (Meta/Google deplatforming Belarusian state media); `meta-contacts-*.pdf` (Georgia 2024); primer.

### Africa / Nigeria / Burkina Faso
- Russia (as above); Nigeria's 2019 election disinfo → senate "social media bill"; fake health narratives in African countries.
- Doc: primer.

### Venezuela
- Internet shutdowns and platform bans (Maduro-era); 18,225 hours of shutdowns in 2019, ~$8.05 billion in estimated economic loss.
- Doc: primer (p. 41).

### Nicaragua
- Oct 2020 legislation criminalizing "fake news" — an alarm-bell case for press freedom, not a named source.
- Doc: primer (p. 6, case study).

### Syria
- Mass disinfo campaign against the Syria Civil Defense (White Helmets); Russia used propaganda against this volunteer organization.
- Doc: primer (p. 7-9, case study).

### Moldova
- Russian-informed trolls/fakes; civil society tracking prompts Facebook action.
- Doc: primer; `meta-contacts-d6bef7792eda.pdf`; Moldova trusted-partner threads.

### Georgia
- 2024 Foreign Agents Law — Russian-origin accounts; Meta's Content & Product Policy Manager (Mike Bradow) is a USAID contact.
- Doc: `meta-contacts-d6bef7792eda.pdf` (August 16, 2024, Tbilisi).

### Ukraine
- Russian disinfo against Ukraine; Zelenskyy's 2019 campaign machine; election/media-resilience focus.
- Docs: Ukraine/Moldova election-protection threads; primer.

### India (not a source, but scaled context)
- 200M+ WhatsApp users; 4th-largest Facebook market; not a named adversary. Included for scale, not attribution.

## Platforms as distribution (not sources)

The corpus names platforms as the amplifiers/moderation surface, not as sources of misinformation:

- Facebook/Meta — most-frequently-referenced platform (25 disinformation-themed docs)
- YouTube — 19
- Twitter — 13
- WhatsApp — 10
- Instagram — 6
- Google — 10
- Google Vault — 25 docs (as a target/channel)

## Counter-organizations (response architecture, not sources)

USAID (62 docs), Center of Excellence on Democracy/Human Rights/Governance (10), DRG/NSC/State (9-10), State (Global Engagement Center), Internews (12), Global Disinformation Index (6) — the *response* to the above, not the sources.

## Method and limitations

1. **Source documents** cited above are read directly (fmi-engagement content, disinformation primer, meta-contacts, Belarusian-independent-media briefing).
2. Document-level attribution is documented in case studies and briefings, never scored or ranked by the source.
3. Graph co-occurrence counts are heuristics (names sharing documents) — they indicate salience, not responsibility.
4. "Sources" below the named foreign-state actors are mostly places and platforms, not attribution-grade claims.
5. Dollar/effort figures are in prose inside documents, not per-organization tags.
6. The 3 video MP4s in the mirror (webinars) have no transcript and are intentionally excluded.

## Document inventory used

- `fmi-engagement-content-a-aid-e40fd4113259.pdf` (56,288 chars) — FMI engagement content, Aug 2024
- `usaid-disinformation-primer-3-5-21-final-public-18db212f9db2.pdf` (286,369 chars) — February 2021 primer
- `meta-contacts-d6bef7792eda.pdf` (1,584 chars) — Google Vault Meta Contacts, Aug 16, 2024
- `belarusian-independent-media-and-bigtech-briefing-paper-janu.pdf` (missing from text index — referenced but not in summaries_full.jsonl)

## Housekeeping

Files referenced here are in `/home/rich/usaid-docs/docs/`. Graph and summaries: `index/graph.json`, `index/summaries_full.jsonl`. Dollar extraction: `index/dollars.csv`.
