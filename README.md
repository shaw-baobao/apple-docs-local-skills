# apple-docs-local-skills

Local-first Codex skill for Apple documentation lookup without MCP server registration.

This repository contains a reusable skill named `apple-docs-local`.  
It uses Cupertino CLI directly for search/read workflows and falls back to official Apple/Swift sources when local mode is not available.

## Repository Structure

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/
│   └── apple_docs_local.py
└── LICENSE
```

## Requirements

- macOS (recommended)
- Python 3.9+
- `cupertino` CLI installed and available in `PATH`

## Quick Start

### 1. Check local readiness

```bash
python3 scripts/apple_docs_local.py check
```

### 2. Initialize local database (first run)

```bash
cupertino setup
```

### 3. Search documentation

```bash
python3 scripts/apple_docs_local.py search "SwiftUI navigation stack" --source apple-docs --limit 5
```

### 4. Read by URI

```bash
python3 scripts/apple_docs_local.py read "apple-docs://swiftui/documentation/swiftui/navigationstack" --format markdown
```

### 5. Search and read top result in one step

```bash
python3 scripts/apple_docs_local.py read-top "actor isolation in swift" --source apple-docs --format markdown
```

## Skill Usage in Codex

Trigger the skill in prompt:

```text
Use $apple-docs-local to explain SwiftUI navigation APIs.
```

## Fallback Strategy

If local CLI or local database is unavailable, use official sources only:

- <https://developer.apple.com>
- <https://swift.org>
- <https://github.com/swiftlang/swift-evolution>

## License

MIT-style terms in `LICENSE`.
