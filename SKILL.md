---
name: apple-docs-local
description: Local-first Apple documentation skill without MCP registration. Use Cupertino CLI directly for preflight, local search, framework listing, and document reading; fall back to official web sources when local mode is unavailable.
---

# Apple Docs Local

Use this skill when the user wants Apple documentation support without depending on MCP server setup.

## Why this skill

- No MCP registration required.
- Local-first search/read workflow.
- Graceful fallback to official websites when local mode is unavailable.

## Commands

Run commands from this skill directory:

- `python3 scripts/apple_docs_local.py check`
- `python3 scripts/apple_docs_local.py search "<english query>" --source apple-docs --limit 10`
- `python3 scripts/apple_docs_local.py read "<uri>" --format markdown`
- `python3 scripts/apple_docs_local.py read-top "<english query>" --source apple-docs --format markdown`
- `python3 scripts/apple_docs_local.py list-frameworks`

## Standard workflow

1. Preflight:
   - Run `check`.
2. If CLI exists but local DB is missing:
   - Run `cupertino setup`.
3. Search and read with `search` / `read` / `read-top`.
4. If local mode is unavailable:
   - State that local mode is unavailable.
   - Use official sources only: `developer.apple.com`, `swift.org`, `github.com/swiftlang/swift-evolution`.

## Query rules

- Always search in English.
- Use `--source apple-docs` for API definitions.
- Use `--source samples` for practical code patterns.
- Use `--source hig` for design guidance.

## Notes

- This skill does not call MCP tools.
- It uses Cupertino CLI as a standalone backend.
