# Ravenstack MCP Server

MCP server for Jason's second brain - an Obsidian vault of books, manuals, sites, notes, and a parts inventory.

## Setup

```bash
cd /home/sirboydimus/Ravenstack/code
pip install -r requirements.txt
```

## Usage

### Environment Variables

- `RAVENSTACK_VAULT_PATH`: Path to the Obsidian vault (default: `/home/sirboydimus/Ravenstack`)

### Running the Server

```bash
# Stdio mode (for local MCP clients)
python -m ravenstack_mcp.server

# Or with custom vault path
RAVENSTACK_VAULT_PATH=/path/to/vault python -m ravenstack_mcp.server
```

### Testing with MCP Inspector

```bash
npx @modelcontextprotocol/inspector python -m ravenstack_mcp.server
```

## Tools

- `search_brain` - Search the knowledge base (returns citations or "not in the library")
- `read_piece` - Read a full section or note
- `add_knowledge` - Submit knowledge through the gate (source required)
- `collide` - Brainstorm novel connections
- `list_parts` - Inventory by function
- `brain_status` - Vault statistics and health

## Resources

- `ravenstack://guide` - Orientation guide (what Ravenstack is, layout, rules)
- `ravenstack://rules` - The ruleset (the law of Ravenstack)
- `ravenstack://layout` - Vault folder structure

## Architecture

The server teaches any connecting agent what Ravenstack is through its server instructions and resources. No prior knowledge needed - the MCP is self-documenting.
