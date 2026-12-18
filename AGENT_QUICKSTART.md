# Agent Quickstart: Using the Ravenstack MCP Server

This guide shows any AI agent how to use the Ravenstack MCP server to search Jason's second brain, add knowledge through the gate, and brainstorm novel connections.

## Connecting to the Server

The server runs on stdio. Connect via:

```bash
python -m ravenstack_mcp.server
```

Or use an MCP client that supports stdio transport.

## Tools Available

### 1. search_brain - Search the Knowledge Base

**When to use:** You need to find information in the vault, answer a question, or check if something is in the library.

**Parameters:**
- `query` (required): Question or topic to search for
- `limit` (optional, default 10): Maximum results (1-50)
- `response_format` (optional, default "markdown"): "markdown" or "json"

**Example:**
```
query="how does the collision ritual work"
limit=5
```

**Response:**
- If found: Results with file paths and context around matches (citations)
- If not found: "not in the library"

**Important:** Always trace claims back to sources. If search returns nothing, the answer is "not in the library" - don't fabricate information.

### 2. read_piece - Read Full Content

**When to use:** You need the full text of a file or section found in search results.

**Parameters:**
- `piece_id` (required): File path or note name (e.g., "01-sources/books/test-book.md" or "knowledge-collision")
- `response_format` (optional, default "markdown"): "markdown" or "json"

**Example:**
```
piece_id="02-cards/ideas/knowledge-collision.md"
```

**Response:** Full content of the piece.

### 3. add_knowledge - Submit Through the Gate

**When to use:** You have new knowledge to add to the vault.

**Parameters:**
- `content` (required): Knowledge to add (text, note, observation)
- `source` (required): WHERE this came from - URL, book title + author, file path, or "Jason's own note"
- `tags` (optional): Topic tags
- `target_section` (optional, default "00-inbox"): Target vault section
- `response_format` (optional, default "markdown")

**Example:**
```
content="Found this interesting article about..."
source="https://example.com/article"
tags=["research", "relevant-to-project-x"]
```

**CRITICAL:** The gate REJECTS submissions without a source. This is non-negotiable. Always provide where the knowledge came from.

**Response:** Confirmation with file path, or rejection message if no source provided.

### 4. collide - Brainstorm Novel Connections

**When to use:** You want to generate novel ideas by combining a seed idea with far-apart concepts from the brain.

**Parameters:**
- `seed` (required): What you want to collide - a problem, want, part, or idea
- `focus` (optional): Focus area or constraint

**Example:**
```
seed="build a weekend project using parts on hand"
focus="electronics and woodworking"
```

**Response:**
- Far-apart cards from the brain that might combine with the seed
- Parts from inventory matched by function
- Collision suggestions for Jason to rate and refine

**Key point:** This is about NOVEL connections, not obvious ones. Look for far-apart domains that could intersect in interesting ways.

### 5. list_parts - Inventory by Function

**When to use:** You need to find parts available for building something.

**Parameters:**
- `function` (optional): Filter by function (e.g., "fastening", "cutting", "electrical")
- `limit` (optional, default 20): Maximum parts to return (1-100)
- `response_format` (optional, default "markdown")

**Example:**
```
function="microcontroller"
limit=10
```

**Response:** List of parts with name, function, quantity, and notes.

### 6. brain_status - Vault Statistics

**When to use:** You want to know the current state of the vault.

**Parameters:** None required

**Response:** Vault path, file counts per section, last updated timestamp.

## Resources (Read-Only Data)

These are available as MCP resources that clients can read:

- `ravenstack://guide` - Full orientation guide (what Ravenstack is, layout, rules)
- `ravenstack://rules` - The ruleset in detail
- `ravenstack://layout` - Vault folder structure

**Tip:** Read these resources when you first connect to understand what Ravenstack is and how to use it.

## Server Instructions

When you connect, the server provides embedded instructions that teach you:
- What Ravenstack is (second brain, evidence + brain layers)
- The vault layout (all folders and their purposes)
- The ruleset (the 12 rules of Ravenstack)
- How to use each tool
- Critical constraints (gate, citations, privacy)

You don't need prior knowledge - the MCP is self-documenting.

## Workflow Examples

### Example 1: Answer a Question

1. Call `search_brain` with the question
2. If results found, cite the source (book + page/file)
3. If no results, say "not in the library"
4. Optionally use `read_piece` to get full context around a hit

### Example 2: Add Knowledge

1. Prepare the knowledge content
2. Identify the source (REQUIRED)
3. Call `add_knowledge` with content, source, and optional tags
4. If rejected, the source was missing - add it and retry

### Example 3: Brainstorm Ideas

1. Define the seed (problem, want, part, or idea)
2. Call `collide` with the seed and optional focus
3. Review far-apart cards and matched parts
4. Generate novel connection suggestions
5. Present to Jason for rating (he decides what's worth a weekend)

### Example 4: Find Parts for a Build

1. Call `list_parts` with the function you need (e.g., "microcontroller", "fastening")
2. Review available parts, quantities, and locations
3. Use the parts in your build plan

## Critical Constraints

1. **GATE:** Never add knowledge without a source - submissions are rejected
2. **CITATIONS:** Always cite sources for claims - "not in the library" if unknown
3. **PRIVACY:** Never expose vault contents publicly - this is private, tailnet-only
4. **NOVELTY:** When colliding, focus on far-apart connections, not obvious ones
5. **JASON RATES:** Collision ideas are starting points - Jason rates and decides

## Response Formats

Most tools support two formats:
- **markdown** (default): Human-readable, good for models to read
- **json**: Structured data, good for programmatic processing

Specify with the `response_format` parameter.

## Error Handling

- If a tool returns an error, read the error message - it usually says how to fix it
- If `add_knowledge` rejects, provide a source
- If `read_piece` fails, check the piece_id is correct
- If `search_brain` returns nothing, the answer is "not in the library"

## Next Steps

After connecting, read the `ravenstack://guide` resource to get the full orientation, then start using the tools.
