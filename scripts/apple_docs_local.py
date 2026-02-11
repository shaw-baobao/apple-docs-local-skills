#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


DEFAULT_CLI = os.environ.get("APPLE_DOCS_LOCAL_CLI", "cupertino")
DEFAULT_DB = str(Path.home() / ".cupertino" / "search.db")


def run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def find_cli(cli: str) -> str | None:
    # Resolve executable path in a safe, cross-platform way.
    if "/" in cli:
        path = Path(cli).expanduser()
        return str(path) if path.exists() else None
    return shutil.which(cli)


def parse_json_output(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON output: {exc}") from exc


def build_base_command(cli: str) -> list[str]:
    resolved = find_cli(cli)
    if not resolved:
        raise FileNotFoundError(f"CLI not found: {cli}")
    return [resolved]


def cmd_check(args: argparse.Namespace) -> int:
    cli_path = find_cli(args.cli)
    db_path = Path(args.search_db).expanduser()
    status = {
        "cli": args.cli,
        "cli_path": cli_path,
        "cli_available": cli_path is not None,
        "search_db": str(db_path),
        "search_db_exists": db_path.exists(),
    }
    status["ready"] = bool(status["cli_available"] and status["search_db_exists"])
    print(json.dumps(status, ensure_ascii=False, indent=2))
    return 0


def cmd_list_frameworks(args: argparse.Namespace) -> int:
    command = build_base_command(args.cli) + [
        "list-frameworks",
        "--format",
        "json",
        "--search-db",
        args.search_db,
    ]
    result = run_command(command)
    if result.returncode != 0:
        sys.stderr.write(result.stderr.strip() + "\n")
        return result.returncode
    print(result.stdout.strip())
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    command = build_base_command(args.cli) + [
        "search",
        args.query,
        "--format",
        "json",
        "--limit",
        str(args.limit),
        "--search-db",
        args.search_db,
    ]
    if args.source and args.source != "all":
        command += ["--source", args.source]
    if args.framework:
        command += ["--framework", args.framework]

    result = run_command(command)
    if result.returncode != 0:
        sys.stderr.write(result.stderr.strip() + "\n")
        return result.returncode
    print(result.stdout.strip())
    return 0


def cmd_read(args: argparse.Namespace) -> int:
    command = build_base_command(args.cli) + [
        "read",
        args.uri,
        "--format",
        args.format,
        "--search-db",
        args.search_db,
    ]
    result = run_command(command)
    if result.returncode != 0:
        sys.stderr.write(result.stderr.strip() + "\n")
        return result.returncode
    print(result.stdout.strip())
    return 0


def extract_first_uri(payload: Any) -> str | None:
    # Unified search format: {"sources":[{"results":[{"uri":"..."}]}]}
    if isinstance(payload, dict):
        sources = payload.get("sources")
        if isinstance(sources, list):
            for source in sources:
                if not isinstance(source, dict):
                    continue
                results = source.get("results")
                if isinstance(results, list):
                    for item in results:
                        if isinstance(item, dict) and isinstance(item.get("uri"), str):
                            return item["uri"]
    # Docs-only format: [{"uri":"..."}]
    if isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict) and isinstance(item.get("uri"), str):
                return item["uri"]
    return None


def cmd_read_top(args: argparse.Namespace) -> int:
    search_command = build_base_command(args.cli) + [
        "search",
        args.query,
        "--format",
        "json",
        "--limit",
        str(args.limit),
        "--search-db",
        args.search_db,
    ]
    if args.source and args.source != "all":
        search_command += ["--source", args.source]
    if args.framework:
        search_command += ["--framework", args.framework]

    search_result = run_command(search_command)
    if search_result.returncode != 0:
        sys.stderr.write(search_result.stderr.strip() + "\n")
        return search_result.returncode

    try:
        payload = parse_json_output(search_result.stdout)
    except ValueError as exc:
        sys.stderr.write(str(exc) + "\n")
        return 2

    uri = extract_first_uri(payload)
    if not uri:
        sys.stderr.write("No readable document URI found in search results.\n")
        return 3

    read_command = build_base_command(args.cli) + [
        "read",
        uri,
        "--format",
        args.format,
        "--search-db",
        args.search_db,
    ]
    read_result = run_command(read_command)
    if read_result.returncode != 0:
        sys.stderr.write(read_result.stderr.strip() + "\n")
        return read_result.returncode

    print(read_result.stdout.strip())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="apple_docs_local",
        description="Local Apple documentation helper without MCP.",
    )
    parser.add_argument("--cli", default=DEFAULT_CLI, help="Cupertino CLI command or path.")
    parser.add_argument(
        "--search-db",
        default=DEFAULT_DB,
        help="Path to search.db (default: ~/.cupertino/search.db).",
    )

    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    p_check = subparsers.add_parser("check", help="Check local CLI and database readiness.")
    p_check.set_defaults(func=cmd_check)

    p_list = subparsers.add_parser("list-frameworks", help="List frameworks from local database.")
    p_list.set_defaults(func=cmd_list_frameworks)

    p_search = subparsers.add_parser("search", help="Search documentation locally.")
    p_search.add_argument("query", help="Search query (English recommended).")
    p_search.add_argument(
        "--source",
        default="all",
        choices=[
            "all",
            "apple-docs",
            "samples",
            "hig",
            "apple-archive",
            "swift-evolution",
            "swift-org",
            "swift-book",
            "packages",
        ],
        help="Search source filter.",
    )
    p_search.add_argument("--framework", help="Framework filter, e.g. swiftui.")
    p_search.add_argument("--limit", type=int, default=10, help="Maximum result count.")
    p_search.set_defaults(func=cmd_search)

    p_read = subparsers.add_parser("read", help="Read document by URI.")
    p_read.add_argument("uri", help="Document URI.")
    p_read.add_argument(
        "--format",
        default="markdown",
        choices=["json", "markdown"],
        help="Read output format.",
    )
    p_read.set_defaults(func=cmd_read)

    p_read_top = subparsers.add_parser("read-top", help="Search first, then read top match.")
    p_read_top.add_argument("query", help="Search query (English recommended).")
    p_read_top.add_argument(
        "--source",
        default="all",
        choices=[
            "all",
            "apple-docs",
            "samples",
            "hig",
            "apple-archive",
            "swift-evolution",
            "swift-org",
            "swift-book",
            "packages",
        ],
        help="Search source filter.",
    )
    p_read_top.add_argument("--framework", help="Framework filter, e.g. swiftui.")
    p_read_top.add_argument("--limit", type=int, default=10, help="Search result limit.")
    p_read_top.add_argument(
        "--format",
        default="markdown",
        choices=["json", "markdown"],
        help="Read output format.",
    )
    p_read_top.set_defaults(func=cmd_read_top)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        sys.stderr.write(str(exc) + "\n")
        return 127


if __name__ == "__main__":
    sys.exit(main())
