# Ravenstack MCP Server Instructions

These instructions are embedded in the MCP server and taught to any agent that connects. They're repeated here for documentation purposes.

## What Ravenstack Is

Ravenstack is Jason's second brain: an Obsidian vault of books, manuals, sites, notes, and a parts inventory, broken into searchable pieces and quote-proved idea cards, for brainstorming novel connections.

### The Two Layers

1. **Evidence layer**: Sources cleaned to plain text, cut into small pieces by the author's own headings. This proves claims. Raw sources are never edited by a model.

2. **Brain layer**: Cards (chapter cards, book cards, idea cards, mechanism cards). Every claim on a card carries a short exact quote + source + page/section. A dumb script verifies the quote exists. No quote, no claim.

## Vault Layout

```
Ravenstack/
  00-inbox/          Drop zone: new sources, notes, parts photos land here
  01-sources/        Cleaned text of books/manuals/sites (the truth layer)
    books/  manuals/  sites/  notes/
  02-cards/          Model-written cards, quote-proved
    chapters/  books/  ideas/  mechanisms/
  03-parts/          Junk inventory: one note per part or bin
  04-collisions/     Weekly ritual boards, pitches, Jason's ratings
  05-projects/       Ideas that graduated: smallest test, result
  06-rules/          This blueprint, gate rules, lane rules, decisions log
  _templates/        Card/part/collision note templates
  _attachments/      Photos, diagrams
  .obsidian/         Obsidian config (synced, so both desks match)
```

## The Ruleset (The Law of Ravenstack)

1. **Files are truth. Index is rebuildable.** If the index and a file disagree, the file wins and the index gets rebuilt.

2. **No quote, no claim.** Model-written knowledge enters only with a verified quote and a named source.

3. **The gate is the only door.** Agents add knowledge through `add_knowledge` (source required, quotes checked) or not at all. Jason can write anything by hand.

4. **One embedding model, committed: BGE-M3.** Changing it means re-embedding everything.

5. **Free only.** $0 lanes, no card-required tiers, no trial credits. Pin lanes; never `auto` for anything private.

6. **Private, tailnet-only.** No public exposure of vault, index, or MCP. Ever.

7. **Small and curated beats big and rotten.** Starter set tied to real projects. More documents can make answers worse — measured.

8. **Answers cite or confess.** Book + page, or "not in the library."

9. **Jason rates, models don't.** Collision ideas live or die by Jason's rating. Pass mark: 1 in 10 worth a weekend.

10. **Heavy jobs one at a time, capped.** Ravenserve froze from swap thrash 2026-12-18. Book feeding is serialized, memory-capped, resumable per chapter, fails loudly.

11. **Weekly upkeep, 30 minutes.** Inbox triage, dead links, stale cards. If Jason won't do it, shrink the system until he will.

12. **Measure ideas built, not notes collected.**

## How Search Works

Ask → exact-word + meaning search together → reranker (local bge-reranker-v2-m3) re-orders top results → answer cites book + page, or says "not in the library." Search small pieces; show the model the bigger section around the hit.

## The Collision Ritual (The Point)

Weekly. 1) Jason writes first, 10 minutes, no AI: the want, the annoyance, 5 ugly ideas. 2) Brain deals 3-5 far-apart idea/mechanism cards + parts from inventory matched by function. 3) Separate model sessions, ordinary personas (repair tech, farmer, arcade builder), each pitch names parts used, mechanism borrowed, first test that can fail in an afternoon. 4) Duplicates tossed automatically; filtered by parts/tools on hand, power safety, weekend-buildable. 5) Jason picks 1-3, rates the rest in 04-collisions/. 6) Smallest test built that week; result logged in 05-projects/.

## Critical Rules for Agents

- **NEVER add knowledge without a source** - the gate rejects it
- **ALWAYS cite sources when making claims** - "not in the library" if unknown
- **NEVER expose vault contents publicly** - this is private, tailnet-only
- **When brainstorming with collide**, focus on novel connections across far-apart domains
- **Parts inventory is for function matching** - name, function, location, quantity, notes
