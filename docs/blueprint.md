# RAVENSTACK — Blueprint, Ruleset, and Layout
Date: 2026-12-18. Status: draft for Jason's ruling. Nothing built yet.

## What Ravenstack is

One name for the whole animal: an Obsidian vault full of knowledge —
books, manuals, indexed sites, notes, parts inventory — broken into
small searchable pieces and short idea cards, with a plug (MCP) so any
model or agent Jason owns can search it, add to it through a gate, and
collide far-apart ideas into project pitches. The point is novel
connections: trash to treasure, genius brainstorms. Lookup is a side
effect, not the purpose.

## The shape (where things live)

- **Ravenserve = home base.** Master copy of the vault. Runs the
  feeding pipeline, search index, collision ritual, and the MCP plug.
  Always on, tailnet-only, private.
- **BoydsComp = Jason's desk.** Synced copy of the vault. Jason lives
  in Obsidian here: reads cards, writes notes, drops in new sources.
- **Syncthing = courier.** Syncs the plain files between the two.
  Free, private. Does NOT sync the search index (rebuilt on
  ravenserve from files) and does NOT sync raw book binaries unless
  Jason rules otherwise.
- **Obsidian = the body, not just a window.** The vault is
  Obsidian-native: cards are notes, wikilinks connect them, properties
  carry metadata, Bases/Canvas show inventory and collision boards,
  plugins where they help. Agents drive the vault through MCP/CLI.
- **Repo = code only.** Pipeline, search, ritual, MCP plug. Knowledge
  never goes in Git. Old repo ravenstack-core: audit running
  2026-12-18; wipe/fresh decision is Jason's after the audit.
- **FreeLLMAPI = model lanes.** Embeddings proven live 2026-12-18:
  `bge-m3` through the gateway works (1024 dims). `auto` embedding
  route is broken; catalog embedding names are mangled — always ask
  by family name. Distill/chat lanes: free/$0 only, pinned, never
  `auto` for private material, miner-visible lanes public-only.

## Vault layout (Obsidian-native)

```
Ravenstack/
  00-inbox/          drop zone: new sources, notes, parts photos land here
  01-sources/        cleaned text of books/manuals/sites (the truth layer)
    books/  manuals/  sites/  notes/
  02-cards/          model-written cards, quote-proved
    chapters/  books/  ideas/  mechanisms/
  03-parts/          junk inventory: one note per part or bin
  04-collisions/     weekly ritual boards, pitches, Jason's ratings
  05-projects/       ideas that graduated: smallest test, result
  06-rules/          this blueprint, gate rules, lane rules, decisions log
  _templates/        card/part/collision note templates
  _attachments/      photos, diagrams
  .obsidian/         Obsidian config (synced, so both desks match)
```

Not in the vault: raw PDFs/EPUBs (separate library folder on
ravenserve, referenced by path), the search index (rebuildable),
secrets (never, anywhere in the vault).

## The two layers

1. **Evidence layer** — sources cleaned to plain text, cut into small
   pieces by the author's own headings. This proves claims. Raw
   sources are never edited by a model.
2. **Brain layer** — cards. Chapter cards, book cards, idea cards,
   mechanism cards (how a thing works, in plain words). Every claim
   on a card carries a short exact quote + source + page/section. A
   dumb script verifies the quote exists. No quote, no claim.
   Cards link to each other with wikilinks; the visible Obsidian
   graph is the human map. The card suggests; the chunk proves.

## The ruleset (the law of Ravenstack)

1. **Files are truth. Index is rebuildable.** If the index and a file
   disagree, the file wins and the index gets rebuilt.
2. **No quote, no claim.** Model-written knowledge enters only with
   a verified quote and a named source.
3. **The gate is the only door.** Agents add knowledge through
   `add_knowledge` (source required, quotes checked) or not at all.
   Jason can write anything by hand — it's his vault.
4. **One embedding model, committed: BGE-M3.** Changing it means
   re-embedding everything. Public bulk may embed on free lanes
   (gateway bge-m3 proven; Gonka same model, claimable, untested);
   private material embeds locally or on trusted lanes only.
5. **Free only.** $0 lanes, no card-required tiers, no trial credits.
   Miner-visible lanes (Kitani class) get public material only.
   Pin lanes; never `auto` for anything private.
6. **Private, tailnet-only.** No public exposure of vault, index, or
   MCP. Ever.
7. **Small and curated beats big and rotten.** Starter set tied to
   real projects. More documents can make answers worse — measured.
   Rural Data: excluded, Jason's ruling 2026-12-18, none of it.
8. **Answers cite or confess.** Book + page, or "not in the library."
9. **Jason rates, models don't.** Collision ideas live or die by
   Jason's rating. Pass mark: 1 in 10 worth a weekend.
10. **Heavy jobs one at a time, capped.** Ravenserve froze from swap
    thrash 2026-12-18. Book feeding is serialized, memory-capped,
    resumable per chapter, fails loudly.
11. **Weekly upkeep, 30 minutes.** Inbox triage, dead links, stale
    cards. If Jason won't do it, shrink the system until he will.
12. **Measure ideas built, not notes collected.**

## The manifest (omissions made visible)

Every discovered item gets a manifest row (SQLite): source_id, origin
(URL/path + date), filename, type, hash, page count, and a status per
stage — discovered / downloaded / extracted / indexed — each one of
pending, done, failed, blocked, skipped, review. Counts reconcile at
every stage: discovered = done + failed + blocked + skipped + pending.
Nothing silently vanishes; failures sit in the open until Jason rules.
Diagram honesty: a page with an unreviewed schematic/table is flagged
"image retained, not machine-readable, human review needed" — never
silently treated as extracted. OCR (OCRmyPDF class) for scans, with
mixed-page warnings: a page with a little text plus a scanned image
can be wrongly skipped, and an old OCR layer can be wrong.

## Source notes vs topic notes

One source note per document: what it is, where the original lives,
extraction status, notable sections with pages, reliability limits.
Topic/idea cards synthesize across sources and link back. Separation
keeps an AI summary from quietly becoming a primary source.

## How knowledge flows in (feeding pipeline)

1. Source lands in `00-inbox/` (Jason drops it, or an agent submits
   through the gate). Manifest row created first.
2. Converter turns it into clean text: Docling for books/PDFs/manuals,
   Trafilatura for websites (saved with URL + date). One heavy job
   at a time on ravenserve.
3. Chunker cuts by headings. Chunks get embedded (bge-m3) and indexed
   two ways: exact words (BM25) + meaning (vectors), LanceDB +
   SQLite catalog. Index lives outside the vault.
4. Distill lanes (GLM/Gemini/CLōD class, free) write chapter cards,
   then book card, then idea/mechanism cards. Different model
   validates. Quote-check script gates every claim.
5. Cards land in `02-cards/` as Obsidian notes with properties
   (source, page, tags, confidence) and wikilinks. Jason spot-checks.

## How search works

Ask → exact-word + meaning search together → reranker (local
bge-reranker-v2-m3) re-orders top results → answer cites book + page,
or says not in the library. Search small pieces; show the model the
bigger section around the hit.

## The collision ritual (the point)

Weekly. 1) Jason writes first, 10 minutes, no AI: the want, the
annoyance, 5 ugly ideas. 2) Brain deals 3–5 far-apart idea/mechanism
cards + parts from inventory matched by function. 3) Separate model
sessions, ordinary personas (repair tech, farmer, arcade builder),
each pitch names parts used, mechanism borrowed, first test that can
fail in an afternoon. 4) Duplicates tossed automatically; filtered by
parts/tools on hand, power safety, weekend-buildable. 5) Jason picks
1–3, rates the rest in `04-collisions/`. 6) Smallest test built that
week; result logged in `05-projects/`.

## The MCP plug (build regardless)

Thin new wrapper for the new brain, on ravenserve, tailnet-only.
Tools, and nothing else:

- `search_brain` — ask, get chunks with book + page citations
- `read_piece` — full section around a hit
- `add_knowledge` — submit source/note through the gate
- `collide` — seed in (part/problem/want), far-apart cards + parts out
- `list_parts` — inventory by function
- `brain_status` — indexed / queued / failed

Read tools first; `add_knowledge` ships only with the gate built in.
Wired into claudefree, Crush, Freebuff, Vex. Obsidian vault MCP/CLI
access sits alongside it for direct note work.

## Build order, with pass tests

- **Phase 0 — Prove lanes.** Embeddings: DONE 2026-12-18 (bge-m3 via
  gateway). Left: measure embed/rerank speed + memory on ravenserve;
  one book end to end, timed, no freeze. Gonka claim optional.
- **Phase 1 — The shelf.** Vault folders + templates on ravenserve,
  Syncthing to BoydsComp, Obsidian opens it both places. Starter set
  chosen by Jason. Jason writes 20–30 test questions with expected
  sources before the system answers any.
- **Phase 2 — Feeding pipeline.** Converter + chunker + cards +
  quote gate. Pass: a book goes in, cards come out, every quote
  verifies, a bad book fails loudly.
- **Phase 3 — Search that cites.** Pass: test questions answered
  with correct citations, graded by Jason.
- **Phase 4 — Collision ritual.** Pass: 1-in-10 weekend-worthy over
  a month, Jason rating.
- **Phase 5 — MCP plug.** Pass: each agent searches + cites; junk
  submission rejected by the gate.
- **Later, only if it earns it:** graph experiment on one slice,
  head-to-head vs ritual. Evidence says it may not earn it.

## Open decisions (Jason's)

- Old repo: wipe ravenstack-core fresh, or new repo? (Audit first.)
- Where the books actually live; scans or clean text; starter set.
- Raw book binaries: ravenserve only, or synced to PC too?
- Parts inventory: how deep (name/function/photo enough to start?).
