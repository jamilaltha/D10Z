"""Command line interface for orchestrating connection plans."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Tuple

from .graph import Graph, parse_connection_entry
from .planning import apply_plan_dict, load_plan_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Applies precise connection plans. Use 'A:B' for bidirectional edges and 'A->B' for directed ones."
        )
    )
    parser.add_argument("--plan", type=Path, help="Optional JSON plan file containing add/remove/connect directives.")
    parser.add_argument("--add-node", action="append", default=[], help="Node to add. Can be repeated.")
    parser.add_argument(
        "--remove-node", action="append", default=[], help="Node to remove. Can be repeated (requires existence)."
    )
    parser.add_argument(
        "--connect",
        action="append",
        default=[],
        help="Connection specification. Use 'A:B' for bidirectional or 'A->B' for directed edges.",
    )
    parser.add_argument(
        "--disconnect",
        action="append",
        default=[],
        help="Connection specification to remove. Same syntax as --connect.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional file to write the resulting adjacency map to. Defaults to stdout in JSON format.",
    )
    return parser


def _parse_connection_strings(values: Iterable[str]) -> Tuple[Tuple[str, str, bool], ...]:
    return tuple(parse_connection_entry(value) for value in values)


def run_from_args(args: argparse.Namespace) -> Graph:
    graph = Graph()
    if args.plan:
        plan_data = load_plan_file(args.plan)
        apply_plan_dict(graph, plan_data)
    graph.apply_operations(
        add_nodes=args.add_node,
        remove_nodes=args.remove_node,
        connect=_parse_connection_strings(args.connect),
        disconnect=_parse_connection_strings(args.disconnect),
    )
    return graph


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        graph = run_from_args(args)
    except ValueError as exc:
        parser.error(str(exc))
        return 2  # pragma: no cover - parser.error raises SystemExit
    payload = json.dumps({"adjacency": graph.to_dict()}, indent=2)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
