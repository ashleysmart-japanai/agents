# Summary

Reference material, personas and skills for agents.

- Follow [QMD setup](install.md) for reference lookup, private review history and code indexing.
- Test [Bugs like this one](review/QMD_BUGS.md) against prior reviews.

# Basic setup

## memory

Session memory for keeping live decsions

```
npx claude-mem install
```

## reference

- Look up guidance in the global `reference` collection before acting.
- Add the following MCP settings to the relevant client.

- Claude Code (~/.claude.json or project .mcp.json)

```
{
  "mcpServers": {
    "qmd": {
      "command": "qmd",
      "args": ["mcp"]
    }
  }
}
```

- Codex (~/.codex/config.toml)

```
[mcp_servers.qmd]
command = "qmd"
args = ["mcp"]
```
