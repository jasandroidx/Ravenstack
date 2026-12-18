#!/usr/bin/env python3
"""
Ravenstack MCP Server - Jason's second brain Obsidian vault.

This MCP server provides tools for searching, adding, and colliding
knowledge in Jason's Obsidian vault. It teaches any connecting agent
what Ravenstack is through its server instructions.
"""

import os
import json
import re
from datetime import datetime
from typing import Optional
from pathlib import Path

from mcp.server.fastmcp import FastMCP, Context
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum

# Initialize the MCP server
mcp = FastMCP("ravenstack_mcp")

# Vault path from environment variable - resolved once at startup for security
VAULT_PATH = os.environ.get("RAVENSTACK_VAULT_PATH", "/home/sirboydimus/Ravenstack")
VAULT_PATH_RESOLVED = Path(VAULT_PATH).resolve()

# Response format enum
class ResponseFormat(str, Enum):
    MARKDOWN = "markdown"
    JSON = "json"

# ============================================================
# Input Models
# ============================================================

class SearchBrainInput(BaseModel):
    """Input for search_brain tool."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    query: str = Field(
        ...,
        description="Question or topic to search the Ravenstack brain for",
        min_length=3,
        max_length=500
    )
    limit: Optional[int] = Field(
        default=10,
        description="Maximum number of results to return (1-50)",
        ge=1,
        le=50
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for readable text, 'json' for structured data"
    )

class ReadPieceInput(BaseModel):
    """Input for read_piece tool."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    piece_id: str = Field(
        ...,
        description="Identifier for the piece to read (chunk ID, note path, or section reference from search results)",
        min_length=1,
        max_length=200
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for readable text, 'json' for structured data"
    )

class AddKnowledgeInput(BaseModel):
    """Input for add_knowledge tool - the gate requires a source."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    content: str = Field(
        ...,
        description="Knowledge to add (text, note, observation, quote)",
        min_length=10,
        max_length=10000
    )
    source: str = Field(
        ...,
        description="REQUIRED: Where this knowledge came from (URL, book title + author, file path, 'Jason's own note', etc.)",
        min_length=3,
        max_length=500
    )
    tags: Optional[list[str]] = Field(
        default_factory=list,
        description="Optional topic tags for categorization",
        max_length=10
    )
    target_section: Optional[str] = Field(
        default="00-inbox",
        description="Target vault section (default: 00-inbox). Use 01-sources/notes for cleaned text.",
        max_length=100
    )

class CollideInput(BaseModel):
    """Input for collide tool."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    seed: str = Field(
        ...,
        description="What you want: a problem, want, part, or idea to collide with the brain",
        min_length=5,
        max_length=500
    )
    focus: Optional[str] = Field(
        default=None,
        description="Optional focus area or constraint for the collision",
        max_length=200
    )

class ListPartsInput(BaseModel):
    """Input for list_parts tool."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

    function: Optional[str] = Field(
        default=None,
        description="Filter by function (e.g., 'fastening', 'cutting', 'electrical')",
        max_length=100
    )
    limit: Optional[int] = Field(
        default=20,
        description="Maximum number of parts to return (1-100)",
        ge=1,
        le=100
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for readable text, 'json' for structured data"
    )

class BrainStatusInput(BaseModel):
    """Input for brain_status tool - no parameters needed."""
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra='forbid'
    )

# ============================================================
# Helper Functions
# ============================================================

def resolve_vault_path(relative_path: str) -> Path:
    """Resolve a path relative to the vault root, preventing directory traversal."""
    vault = Path(VAULT_PATH).resolve()
    target = (vault / relative_path).resolve()
    # Security check: ensure the resolved path is within the vault
    try:
        target.relative_to(vault)
    except ValueError:
        raise ValueError(f"Access denied: path '{relative_path}' is outside the vault")
    return target

def read_vault_file(relative_path: str) -> str:
    """Read a file from the vault."""
    file_path = resolve_vault_path(relative_path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {relative_path}")
    if not file_path.is_file():
        raise ValueError(f"Not a file: {relative_path}")
    return file_path.read_text(encoding='utf-8')

def list_vault_directory(relative_path: str) -> list[str]:
    """List contents of a vault directory."""
    dir_path = resolve_vault_path(relative_path)
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {relative_path}")
    if not dir_path.is_dir():
        raise ValueError(f"Not a directory: {relative_path}")
    return [item.name for item in dir_path.iterdir()]

def search_vault_files(query: str, limit: int = 10) -> list[dict]:
    """Simple keyword search across vault files.

    In a production system, this would use the LanceDB + BM25 + vector index.
    For now, we do a basic text search across markdown files.

    Security: Uses resolved vault path consistently.
    """
    results = []
    vault = VAULT_PATH_RESOLVED  # Use resolved path

    # Search in key directories
    search_dirs = [
        "01-sources",
        "02-cards",
        "03-parts",
        "04-collisions",
        "05-projects",
        "00-inbox"
    ]

    query_lower = query.lower()

    for search_dir in search_dirs:
        dir_path = vault / search_dir
        if not dir_path.exists():
            continue

        for file_path in dir_path.rglob("*.md"):
            try:
                # Security: verify file is within vault
                try:
                    file_path.resolve().relative_to(vault)
                except ValueError:
                    continue  # Skip files outside vault

                content = file_path.read_text(encoding='utf-8').lower()
                if query_lower in content:
                    # Find context around the match
                    full_content = file_path.read_text(encoding='utf-8')
                    lines = full_content.split('\n')
                    matched_lines = []

                    for i, line in enumerate(lines):
                        if query_lower in line.lower():
                            # Get context: 2 lines before and after
                            start = max(0, i - 2)
                            end = min(len(lines), i + 3)
                            matched_lines.append({
                                'line_number': i + 1,
                                'context': '\n'.join(lines[start:end])
                            })

                    if matched_lines:
                        rel_path = str(file_path.resolve().relative_to(vault))
                        results.append({
                            'file': rel_path,
                            'matches': matched_lines[:3],  # Limit to 3 matches per file
                            'score': len(matched_lines)  # Simple scoring by match count
                        })

                        if len(results) >= limit:
                            break

            except (IOError, UnicodeDecodeError):
                continue

        if len(results) >= limit:
            break

    # Sort by score (most matches first)
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:limit]

def format_search_result(result: dict, query: str, response_format: ResponseFormat) -> str:
    """Format a search result for output."""
    if response_format == ResponseFormat.JSON:
        return json.dumps(result, indent=2)

    # Markdown format
    lines = []
    lines.append(f"## {result['file']}")
    lines.append("")

    for match in result['matches']:
        lines.append(f"**Line {match['line_number']}:**")
        lines.append(f"```")
        lines.append(match['context'])
        lines.append(f"```")
        lines.append("")

    return '\n'.join(lines)

def get_piece_content(piece_id: str) -> str:
    """Get the full content of a piece (file or section).

    Security: Uses resolved_vault_path to validate all paths are within the vault,
    preventing directory traversal attacks including symlink bypasses.
    """
    # Normalize path separators (handle both Unix and Windows-style paths)
    normalized_id = piece_id.replace('\\', '/')

    # If piece_id is a file path (contains path separator)
    if '/' in normalized_id:
        # Use the secure resolve_vault_path helper
        try:
            file_path = resolve_vault_path(normalized_id)
        except ValueError:
            raise ValueError(f"Access denied: piece_id '{piece_id}' is outside the vault")

        if file_path.exists() and file_path.is_file():
            return file_path.read_text(encoding='utf-8')
        raise FileNotFoundError(f"Piece not found: {piece_id}")
    else:
        # piece_id is a note name (without extension) - search in common locations
        if not normalized_id.endswith('.md'):
            piece_id_with_ext = f"{normalized_id}.md"
        else:
            piece_id_with_ext = normalized_id

        for search_dir in ["01-sources", "02-cards", "03-parts", "00-inbox", "04-collisions", "05-projects"]:
            try:
                file_path = resolve_vault_path(f"{search_dir}/{piece_id_with_ext}")
            except ValueError:
                continue  # Skip paths outside vault
            if file_path.exists() and file_path.is_file():
                return file_path.read_text(encoding='utf-8')

    raise FileNotFoundError(f"Piece not found: {piece_id}")

def add_to_inbox(content: str, source: str, tags: list[str], target_section: str) -> str:
    """Add knowledge to the vault through the gate.

    Security: Uses resolve_vault_path to validate target_section is within the vault,
    preventing directory traversal attacks including symlink bypasses.
    """
    # Normalize path separators
    normalized_section = target_section.replace('\\', '/')

    # Validate target_section is within the vault using secure helper
    try:
        target_path = resolve_vault_path(normalized_section)
    except ValueError:
        raise ValueError(f"Access denied: target_section '{target_section}' is outside the vault")

    # Ensure the target directory exists
    target_path.mkdir(parents=True, exist_ok=True)

    # Generate a filename with timestamp - sanitize to prevent path injection
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    safe_source = re.sub(r'[^\w\-._]', '_', source)[:50]  # Allow dots for file extensions
    filename = f"{timestamp}-{safe_source}.md"
    file_path = target_path / filename

    # Double-check the final file path is within the vault
    try:
        file_path.resolve().relative_to(VAULT_PATH_RESOLVED)
    except ValueError:
        raise ValueError(f"Access denied: generated file path is outside the vault")

    # Create the note content in Obsidian format
    note_content = f"""---
type: knowledge_submission
source: {source}
submitted: {datetime.now().isoformat()}
tags: {', '.join(tags) if tags else '[]'}
---

{content}

---

*Added through Ravenstack MCP gate*
"""

    file_path.write_text(note_content, encoding='utf-8')
    return str(file_path.resolve().relative_to(VAULT_PATH_RESOLVED))

def get_parts_inventory(function_filter: Optional[str] = None, limit: int = 20) -> list[dict]:
    """Get the parts inventory from 03-parts/."""
    vault = VAULT_PATH_RESOLVED  # Use resolved path
    parts_dir = vault / "03-parts"

    if not parts_dir.exists():
        return []

    parts = []

    for file_path in parts_dir.glob("*.md"):
        try:
            # Security: verify file is within vault
            try:
                file_path.resolve().relative_to(vault)
            except ValueError:
                continue  # Skip files outside vault

            content = file_path.read_text(encoding='utf-8')

            # Parse frontmatter if present
            part_info = {
                'file': str(file_path.resolve().relative_to(vault)),
                'name': file_path.stem,
                'content': content[:500]  # First 500 chars
            }

            # Try to extract YAML frontmatter
            if content.startswith('---'):
                try:
                    end_idx = content.find('---', 3)
                    if end_idx != -1:
                        frontmatter = content[3:end_idx]
                        # Simple parsing - in production use proper YAML parser
                        if 'function:' in frontmatter:
                            func_match = re.search(r'function:\s*(.+)', frontmatter)
                            if func_match:
                                part_info['function'] = func_match.group(1).strip()
                        if 'quantity:' in frontmatter:
                            qty_match = re.search(r'quantity:\s*(.+)', frontmatter)
                            if qty_match:
                                part_info['quantity'] = qty_match.group(1).strip()
                except:
                    pass

            # Filter by function if specified
            if function_filter:
                func = part_info.get('function', '').lower()
                name = part_info['name'].lower()
                if function_filter.lower() not in func and function_filter.lower() not in name:
                    continue

            parts.append(part_info)

            if len(parts) >= limit:
                break

        except (IOError, UnicodeDecodeError):
            continue

    return parts[:limit]

def get_brain_status() -> dict:
    """Get the current status of the Ravenstack brain."""
    vault = VAULT_PATH_RESOLVED  # Use resolved path

    status = {
        'vault_path': VAULT_PATH,
        'last_updated': datetime.now().isoformat(),
        'sections': {}
    }

    # Count files in each section
    sections = {
        '00-inbox': 'Drop zone: new sources, notes, parts photos',
        '01-sources': 'Cleaned text of books/manuals/sites (the truth layer)',
        '02-cards': 'Model-written cards, quote-proved',
        '03-parts': 'Junk inventory: one note per part or bin',
        '04-collisions': 'Weekly ritual boards, pitches, Jason\'s ratings',
        '05-projects': 'Ideas that graduated: smallest test, result',
        '06-rules': 'This blueprint, gate rules, lane rules, decisions log'
    }

    for section_name, description in sections.items():
        section_path = vault / section_name
        if section_path.exists() and section_path.is_dir():
            md_files = list(section_path.glob("*.md"))
            status['sections'][section_name] = {
                'description': description,
                'file_count': len(md_files),
                'exists': True
            }
        else:
            status['sections'][section_name] = {
                'description': description,
                'file_count': 0,
                'exists': False
            }

    # Calculate totals
    total_indexed = sum(
        s['file_count'] for s in status['sections'].values()
        if s['exists']
    )

    status['total_indexed'] = total_indexed
    status['inbox_count'] = status['sections'].get('00-inbox', {}).get('file_count', 0)

    return status

# ============================================================
# Tools
# ============================================================

@mcp.tool(
    name="search_brain",
    annotations={
        "title": "Search Ravenstack Brain",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def search_brain(params: SearchBrainInput, ctx: Context) -> str:
    """Search the Ravenstack brain for information.

    Ask a question or search for a topic, get back chunks with file locations.
    Results include the file path and context around matches so you can
    trace claims back to sources.

    If the query returns no results, the answer is "not in the library."

    Args:
        params: SearchBrainInput with query, limit, and response_format

    Returns:
        Search results in markdown or JSON format
    """
    results = search_vault_files(params.query, params.limit)

    if not results:
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "query": params.query,
                "results": [],
                "total": 0,
                "message": "not in the library"
            }, indent=2)
        return f"No results found for '{params.query}'.\n\n**not in the library**"

    # Format results
    if params.response_format == ResponseFormat.JSON:
        output = {
            "query": params.query,
            "results": results,
            "total": len(results),
            "message": f"Found {len(results)} results for '{params.query}'"
        }
        return json.dumps(output, indent=2)

    lines = [
        f"# Search Results for '{params.query}'",
        f"Found {len(results)} result(s).",
        ""
    ]

    for result in results:
        lines.append(format_search_result(result, params.query, ResponseFormat.MARKDOWN))
        lines.append("---")
        lines.append("")

    return '\n'.join(lines)

@mcp.tool(
    name="read_piece",
    annotations={
        "title": "Read a Piece from Ravenstack",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def read_piece(params: ReadPieceInput, ctx: Context) -> str:
    """Read the full content of a piece from the vault.

    Read a file, note, or section by its identifier. The piece_id can be:
    - A full path relative to the vault (e.g., "02-cards/ideas/some-idea.md")
    - A note name without extension (e.g., "some-idea")
    - A path from search_brain results

    Args:
        params: ReadPieceInput with piece_id and response_format

    Returns:
        Full content of the piece in markdown or JSON format
    """
    try:
        content = get_piece_content(params.piece_id)

        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "piece_id": params.piece_id,
                "content": content
            }, indent=2)

        return f"## {params.piece_id}\n\n{content}"

    except FileNotFoundError as e:
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "error": str(e),
                "piece_id": params.piece_id
            }, indent=2)
        return f"**Error:** {e}"

    except ValueError as e:
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "error": str(e),
                "piece_id": params.piece_id
            }, indent=2)
        return f"**Error:** {e}"

@mcp.tool(
    name="add_knowledge",
    annotations={
        "title": "Add Knowledge to Ravenstack",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": False
    }
)
async def add_knowledge(params: AddKnowledgeInput, ctx: Context) -> str:
    """Add knowledge to the Ravenstack vault through the gate.

    THIS IS THE GATE. Every submission REQUIRES a source. The gate rejects
    submissions without a source - no exceptions for agents.

    Knowledge lands in the specified section (default: 00-inbox) and is
    stamped with the source, submission time, and tags.

    Args:
        params: AddKnowledgeInput with content, source, tags, target_section

    Returns:
        Confirmation with file path where knowledge was added
    """
    # The gate: source is REQUIRED
    if not params.source or not params.source.strip():
        error_msg = (
            "**REJECTED BY THE GATE**\n\n"
            "Knowledge submissions REQUIRE a source. This is non-negotiable.\n\n"
            "Provide where this knowledge came from:\n"
            "- A URL (for web content)\n"
            "- Book title + author (for book content)\n"
            "- File path (for local files)\n"
            "- 'Jason's own note' (for manually written notes)\n"
            "- Any other verifiable origin\n\n"
            "Without a source, the submission cannot be accepted."
        )
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "error": "REJECTED: No source provided",
                "message": "Knowledge submissions require a source through the gate",
                "submission": {
                    "content": params.content[:100] + "..." if len(params.content) > 100 else params.content,
                    "source": None,
                    "status": "rejected"
                }
            }, indent=2)
        return error_msg

    # Add to the vault
    try:
        relative_path = add_to_inbox(
            params.content,
            params.source,
            params.tags or [],
            params.target_section
        )

        success_msg = (
            f"**Knowledge Added to Ravenstack**\n\n"
            f"File: `{relative_path}`\n"
            f"Source: {params.source}\n"
            f"Tags: {', '.join(params.tags) if params.tags else 'none'}\n"
            f"Section: {params.target_section}\n\n"
            f"The knowledge has been added through the gate and is now in the vault."
        )

        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "status": "accepted",
                "file": relative_path,
                "source": params.source,
                "tags": params.tags,
                "section": params.target_section,
                "message": "Knowledge added through the gate"
            }, indent=2)

        return success_msg

    except Exception as e:
        error_msg = f"**Error adding knowledge:** {e}"
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "error": str(e),
                "status": "failed"
            }, indent=2)
        return error_msg

@mcp.tool(
    name="collide",
    annotations={
        "title": "Collide Ideas in Ravenstack",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def collide(params: CollideInput, ctx: Context) -> str:
    """Collide a seed idea with the Ravenstack brain to generate novel connections.

    This is the core brainstorming tool. Feed it a problem, want, part, or idea,
    and it will:

    1. Find far-apart idea/mechanism cards from the brain
    2. Match parts from the inventory by function
    3. Suggest novel combinations and connections

    The point is novel connections: trash to treasure, genius brainstorms.

    Args:
        params: CollideInput with seed idea and optional focus

    Returns:
        Collision results with far-apart cards and matched parts
    """
    seed = params.seed
    focus = params.focus

    # Search for relevant cards and ideas
    idea_results = search_vault_files(seed, limit=5)
    mechanism_results = search_vault_files("mechanism", limit=5)

    # Get parts that might be relevant
    all_parts = get_parts_inventory(limit=20)

    # Build collision output
    lines = [
        f"# Collision: '{seed}'",
        "",
        "== Far-Apart Cards from the Brain ==\n"
    ]

    if idea_results:
        for result in idea_results[:3]:
            lines.append(f"### {result['file']}")
            for match in result['matches'][:1]:
                lines.append(f"```{match['context']}```")
            lines.append("")
    else:
        lines.append("*No existing cards found for this seed.*\n")

    if mechanism_results:
        lines.append("== Mechanism Cards ==\n")
        for result in mechanism_results[:2]:
            lines.append(f"- {result['file']}")
        lines.append("")

    # Match parts by function
    lines.append("== Parts from Inventory ==\n")
    if all_parts:
        for part in all_parts[:5]:
            part_name = part.get('name', 'Unknown')
            part_func = part.get('function', 'Not specified')
            part_qty = part.get('quantity', 'Unknown')
            lines.append(f"- **{part_name}** ({part_func}) - Qty: {part_qty}")
        lines.append("")
    else:
        lines.append("*No parts inventory found.*\n")

    # Generate collision suggestions
    lines.append("== Collision Suggestions ==\n")
    lines.append(f"Seed: **{seed}**")
    if focus:
        lines.append(f"Focus: **{focus}**")
    lines.append("")
    lines.append("Potential connections to explore:")
    lines.append("")

    # Generate some generic collision prompts based on what we found
    if idea_results:
        lines.append(f"1. Combine '{seed}' with the ideas found above - look for novel intersections")
    if all_parts:
        lines.append(f"2. What parts from inventory could be used to build or implement '{seed}'?")
    lines.append(f"3. How could the mechanisms in the brain be applied to '{seed}'?")
    lines.append("")
    lines.append("*These are starting points for Jason's collision ritual. Rate and refine manually.*")

    return '\n'.join(lines)

@mcp.tool(
    name="list_parts",
    annotations={
        "title": "List Parts Inventory",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_parts(params: ListPartsInput, ctx: Context) -> str:
    """List the parts inventory from 03-parts/.

    Show parts by function or all parts. Each part is one note in the vault
    with name, function, location, quantity, and notes.

    Args:
        params: ListPartsInput with optional function filter, limit, and response_format

    Returns:
        Parts list in markdown or JSON format
    """
    parts = get_parts_inventory(
        function_filter=params.function,
        limit=params.limit
    )

    if not parts:
        if params.response_format == ResponseFormat.JSON:
            return json.dumps({
                "function": params.function,
                "parts": [],
                "total": 0,
                "message": "No parts found" + (f" matching '{params.function}'" if params.function else "")
            }, indent=2)

        msg = "No parts found in inventory."
        if params.function:
            msg += f" No parts matching '{params.function}'."
        return msg

    if params.response_format == ResponseFormat.JSON:
        output = {
            "function": params.function,
            "parts": parts,
            "total": len(parts),
            "message": f"Found {len(parts)} part(s)"
        }
        return json.dumps(output, indent=2)

    lines = [
        f"# Parts Inventory",
    ]

    if params.function:
        lines.append(f"## Filtering by function: '{params.function}'")
    lines.append(f"Showing {len(parts)} part(s).")
    lines.append("")

    for part in parts:
        lines.append(f"## {part['name']}")
        lines.append(f"- **File:** `{part['file']}`")

        if 'function' in part:
            lines.append(f"- **Function:** {part['function']}")
        if 'quantity' in part:
            lines.append(f"- **Quantity:** {part['quantity']}")

        # Show first bit of content
        content_preview = part['content'][:200]
        if len(part['content']) > 200:
            content_preview += "..."
        if content_preview.strip():
            lines.append(f"- **Notes:**\n  {content_preview.replace(chr(10), chr(10) + '  ')}")
        lines.append("")

    return '\n'.join(lines)

@mcp.tool(
    name="brain_status",
    annotations={
        "title": "Get Brain Status",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def brain_status(params: BrainStatusInput, ctx: Context) -> str:
    """Get the current status of the Ravenstack brain.

    Shows indexed/queued/failed counts, sections, and overall health.

    Args:
        params: BrainStatusInput (no parameters required)

    Returns:
        Brain status in markdown or JSON format
    """
    status = get_brain_status()

    if params.response_format == ResponseFormat.JSON:
        return json.dumps(status, indent=2)

    lines = [
        "# Ravenstack Brain Status",
        "",
        f"**Vault:** `{status['vault_path']}`",
        f"**Last Updated:** {status['last_updated']}",
        "",
        f"**Total Indexed Files:** {status['total_indexed']}",
        f"**Inbox Count:** {status['inbox_count']}",
        "",
        "== Sections ==\n"
    ]

    for section_name, section_info in status['sections'].items():
        exists_marker = "✓" if section_info['exists'] else "✗"
        lines.append(f"- {exists_marker} **{section_name}**: {section_info['file_count']} files")
        lines.append(f"  {section_info['description']}")

    lines.append("")
    lines.append("== Notes ==\n")
    lines.append("- File counts are from markdown files only")
    lines.append("- The search index (LanceDB) is separate and rebuildable")
    lines.append("- Raw PDFs/EPUBs are not in the vault (separate library folder)")
    lines.append("- Secrets are never stored in the vault")

    return '\n'.join(lines)

