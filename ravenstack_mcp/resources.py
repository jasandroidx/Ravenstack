"""Ravenstack MCP Resources - guide, rules, and layout.

Resources expose vault metadata as read-only URIs that clients can read
and attach as context. These teach any connecting agent what Ravenstack is.
"""

from mcp.server.fastmcp import FastMCP, Context
import os

from ravenstack_mcp import mcp, VAULT_PATH

# Vault layout constant
VAULT_LAYOUT = """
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
"""

RULESET = """
The Ruleset (the law of Ravenstack):

1. Files are truth. Index is rebuildable. If the index and a file disagree,
   the file wins and the index gets rebuilt.

2. No quote, no claim. Model-written knowledge enters only with a verified
   quote and a named source.

3. The gate is the only door. Agents add knowledge through add_knowledge
   (source required, quotes checked) or not at all. Jason can write anything
   by hand — it's his vault.

4. One embedding model, committed: BGE-M3. Changing it means re-embedding
   everything. Public bulk may embed on free lanes (gateway bge-m3 proven);
   private material embeds locally or on trusted lanes only.

5. Free only. $0 lanes, no card-required tiers, no trial credits.
   Miner-visible lanes (Kitani class) get public material only.
   Pin lanes; never auto for anything private.

6. Private, tailnet-only. No public exposure of vault, index, or MCP. Ever.

7. Small and curated beats big and rotten. Starter set tied to real projects.
   More documents can make answers worse — measured. Rural Data: excluded,
   Jason's ruling 2026-12-18, none of it.

8. Answers cite or confess. Book + page, or "not in the library."

9. Jason rates, models don't. Collision ideas live or die by Jason's rating.
   Pass mark: 1 in 10 worth a weekend.

10. Heavy jobs one at a time, capped. Ravenserve froze from swap thrash
    2026-12-18. Book feeding is serialized, memory-capped, resumable per
    chapter, fails loudly.

11. Weekly upkeep, 30 minutes. Inbox triage, dead links, stale cards.
    If Jason won't do it, shrink the system until he will.

12. Measure ideas built, not notes collected.
"""

GUIDE = f"""
You are connected to Ravenstack, Jason's second brain: an Obsidian vault of
books, manuals, sites, notes, and a parts inventory, broken into searchable
pieces and quote-proved idea cards, for brainstorming novel connections.

== What Ravenstack Is ==

A personal knowledge system built on Obsidian where:

- Evidence layer: sources cleaned to plain text, cut into small pieces by
  the author's own headings. This proves claims. Raw sources are never edited
  by a model.

- Brain layer: cards. Chapter cards, book cards, idea cards, mechanism cards
  (how a thing works, in plain words). Every claim on a card carries a short
  exact quote + source + page/section. A dumb script verifies the quote exists.
  No quote, no claim.

Cards link to each other with wikilinks; the visible Obsidian graph is the
human map. The card suggests; the chunk proves.

== Vault Layout ==

{VAULT_LAYOUT}

Not in the vault: raw PDFs/EPUBs (separate library folder on ravenserve,
referenced by path), the search index (rebuildable), secrets (never, anywhere
in the vault).

== How Knowledge Flows In (Feeding Pipeline) ==

1. Source lands in 00-inbox/ (Jason drops it, or an agent submits through the
   gate). Manifest row created first.

2. Converter turns it into clean text: Docling for books/PDFs/manuals,
   Trafilatura for websites (saved with URL + date). One heavy job at a time
   on ravenserve.

3. Chunker cuts by headings. Chunks get embedded (bge-m3) and indexed two
   ways: exact words (BM25) + meaning (vectors), LanceDB + SQLite catalog.
   Index lives outside the vault.

4. Distill lanes (GLM/Gemini/CLōD class, free) write chapter cards, then book
   card, then idea/mechanism cards. Different model validates. Quote-check
   script gates every claim.

5. Cards land in 02-cards/ as Obsidian notes with properties (source, page,
   tags, confidence) and wikilinks. Jason spot-checks.

== How Search Works ==

Ask → exact-word + meaning search together → reranker (local
bge-reranker-v2-m3) re-orders top results → answer cites book + page,
or says not in the library. Search small pieces; show the model the bigger
section around the hit.

== The Collision Ritual (The Point) ==

Weekly. 1) Jason writes first, 10 minutes, no AI: the want, the annoyance,
5 ugly ideas. 2) Brain deals 3-5 far-apart idea/mechanism cards + parts from
inventory matched by function. 3) Separate model sessions, ordinary personas
(repair tech, farmer, arcade builder), each pitch names parts used, mechanism
borrowed, first test that can fail in an afternoon. 4) Duplicates tossed
automatically; filtered by parts/tools on hand, power safety,
weekend-buildable. 5) Jason picks 1-3, rates the rest in 04-collisions/.
6) Smallest test built that week; result logged in 05-projects/.

== The MCP Plug ==

Tools, and nothing else:
- search_brain — ask, get chunks with book + page citations
- read_piece — full section around a hit
- add_knowledge — submit source/note through the gate
- collide — seed in (part/problem/want), far-apart cards + parts out
- list_parts — inventory by function
- brain_status — indexed / queued / failed

Read tools first; add_knowledge ships only with the gate built in.
Wired into claudefree, Crush, Freebuff, Vex. Obsidian vault MCP/CLI access
sits alongside it for direct note work.

== Critical Rules for Agents ==

- NEVER add knowledge without a source - the gate rejects it
- ALWAYS cite sources when making claims - "not in the library" if unknown
- NEVER expose vault contents publicly - this is private, tailnet-only
- When brainstorming with collide, focus on novel connections across far-apart
  domains
- Parts inventory is for function matching - name, function, location, quantity,
  notes
"""

# Resource for the guide
@mcp.resource("ravenstack://guide")
def get_guide() -> str:
    """Ravenstack orientation guide - what it is, vault layout, and operating rules."""
    return GUIDE

# Resource for the ruleset
@mcp.resource("ravenstack://rules")
def get_rules() -> str:
    """The Ravenstack ruleset - the law of Ravenstack."""
    return RULESET

# Resource for the vault layout
@mcp.resource("ravenstack://layout")
def get_layout() -> str:
    """The Ravenstack vault layout - folder structure and purpose."""
    return VAULT_LAYOUT
