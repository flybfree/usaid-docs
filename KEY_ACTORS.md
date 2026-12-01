# Key Actors — USAID Documents Mirror

Derived from `index/graph.json` (668 nodes, 8,332 co-occurrence edges — co-occurrence, not causality) and `index/summaries_full.jsonl` (204 whole-/chunked-document summaries). Model: inkling-2-mini. Generated 2026-12-01. **Objectives are paraphrases of what the documents do in each person's thread — model-extracted, not verified ground truth.**

## Key persons (ranked by document count)

1. **Vera Zakem** (57 docs) — USAID; works across DRG/IT/MDM (mis/dis/mal-information), engagement with Meta/Google/YouTube, disinformation resilience.
   *Objectives:* build USAID's whole-of-agency MDM response; advocate with tech companies (trusted partners, election protection, independent media, information-space integrity); help launch the Agency-wide Information Resilience Council (with DA Coleman).
   *Co-occurring orgs:* USAID (44), YouTube (20), Google Vault (15), Meta (12), Internews (12), Moldova (12).
2. **Johnny Walsh** (34) — USAID; Google Vault; Moldova.
   *Objectives:* interagency + external coordination on disinformation; tech-platform partnerships; Moldova/Ukraine election protection and media resilience.
   *Co-occurring orgs:* USAID (23), Google Vault (14), Moldova (9), Meta (7), Ukraine (7), NSC (7), facebook (6).
3. **Joshua Machleder** (22) — USAID; Internews; Google Vault; Meta/YouTube.
   *Objectives:* draft exploratory USAID–Facebook partnership on content policy; build USAID–Google/Meta initiatives on disinformation resilience and trusted partners.
   *Co-occurring orgs:* USAID (18), Internews (11), YouTube (9), facebook (8), Google Vault (6), Meta (5).
4. **Diana Parzik** (18) — USAID; Google Vault; Center for Democracy/Human Rights/Governance; OITI; DRG.
   *Objectives:* inform cable/coordination on MDM; whole-of-agency MDM strategy (problem definition, interagency coordination, localized solutions).
   *Co-occurring orgs:* USAID (15), Google Vault (10), Center for Democracy/HR/Governance (5), DRG (4), facebook (4).
5. **Josh Blumenfeld** (17) — YouTube/Google; USAID; Moldova/Ukraine.
   *Objectives:* election-protection lessons learned; tech-company policy advocacy (Russian actors, content moderation); Google–USAID coordination on independent media grants.
   *Co-occurring orgs:* YouTube (15), USAID (14), Google (9), Ukraine (8), Internews (7).
6. **Meral Karan** (14) — USAID; Google Vault; State; NSC.
   *Objectives:* cable on MDM space; disinformation response; coordination with State and MDM leadership.
   *Co-occurring orgs:* Google Vault (10), USAID (9), Center for Democracy/HR/Governance (6), Department of State (3).
7. **Shannon Maguire** (14) — USAID; facebook/Meta; IRC; Internews; advisory/outreach.
   *Objectives:* Stop Fake / Open Information Partnership; media-literacy and sensemaking conferences; IRC advisory role.
   *Co-occurring orgs:* USAID (11), Google Vault (6), facebook (6), Meta (5).
8. **Amy Malessa** (12) — USAID; Meta/Facebook; Moldova.
   *Objectives:* Meta engagement on Moldova's trusted partner program, elections, disinformation-resilience pilots.
   *Co-occurring orgs:* USAID (8), facebook (5), Meta (5), Moldova (4).
9. **Sandra Luff** (11) — USAID; Meta; LAC Bureau (Honduras/Guatemala/Central America).
   *Objectives:* Northern Triangle Voices initiative; Meta engagement on LAC digital ecosystem; avoid pressure/legal risk.
   *Co-occurring orgs:* USAID (10), Meta (9), Honduras (5), Guatemala (4), Trusted Partners Program (4).
10. **Cara Thanassi** (10) — USAID; Meta/LAC; Internews; El Salvador/Honduras/Guatemala.
    *Objectives:* Voices Initiative focus on misinformation/harassment/elections/independent media; Meta advocacy for Central America.
    *Co-occurring orgs:* USAID (9), El Salvador (6), Honduras (6), Meta (6), Internews (6).
11. **Adam Kaplan** (9) — USAID; facebook/Meta; Google Vault; OITI.
    *Objectives:* disinformation-resilience outreach; Trusted Partners Program.
    *Co-occurring orgs:* USAID (6), facebook (5), Google Vault (4), Center for Democracy/HR/Governance (4).
12. **Samantha Power** (7) — USAID Administrator.
    *Objectives:* whole-of-agency MDM response memo; MDM governance; Meta/YouTube/Google engagement; Summit for Democracy / elections / information-resilience messaging.

## Common affiliations (co-occurrence)
- **USAID** — near-universal hub (44 docs for Zakem, 23 for Walsh, 18 for Machleder).
- **Google Vault** — ~14-23 docs for ~6-8 key persons.
- **Meta / Facebook** — 46+ docs; tight with Vera Zakem/Johnny Walsh/Joshua Machleder.
- **Google / YouTube** — ~46 docs; tight with Zakem, Walsh, Josh Blumenfeld.
- **Internews** — ~11-12 docs; tight with Joshua Machleder, Shannon Maguire, Cara Thanassi.
- **Moldova** — ~12 docs; **Ukraine** — ~25 docs; **NSC/Department of State** — 7-10 docs for several persons.
- **Center of Excellence on Democracy/Human Rights/Governance** — ~4-6 docs for Diana Parzik, Meral Karan, Adam Kaplan.

## Caveats
- Entity extraction and summaries are model-extracted heuristics, not verified ground truth.
- Edges are co-occurrence counts, not causal claims or formal roles.
- Some entities are duplicates/aliases (e.g., "usaid" vs "us agency for international development"; "cara thanassi" vs "joshua machleder"/"josh machleder").
- Verify any specific claim by opening the documents: `python3 tools/index.py entity "<name>"` or `show "<name>"`.
