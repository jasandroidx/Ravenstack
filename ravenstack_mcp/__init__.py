"""Ravenstack MCP Server - Jason's second brain Obsidian vault."""

import os
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

# Initialize the MCP server
mcp = FastMCP("ravenstack_mcp")

# Vault path from environment variable
VAULT_PATH = os.environ.get("RAVENSTACK_VAULT_PATH", "/home/sirboydimus/Ravenstack")

# Response format enum
class ResponseFormat(str, Enum):
    MARKDOWN = "markdown"
    JSON = "json"
