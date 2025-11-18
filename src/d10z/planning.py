"""Utilities for loading and applying connection plans."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from .graph import Graph, parse_connection_entry


def apply_plan_dict(graph: Graph, plan: Dict[str, object]) -> None:
    """Apply a loose dictionary plan to the provided graph."""
    add_nodes = _string_list(plan.get("add_nodes", []))
    remove_nodes = _string_list(plan.get("remove_nodes", []))
    connect = _normalize_connection_block(plan.get("connect", []))
    disconnect = _normalize_connection_block(plan.get("disconnect", []))
    graph.apply_operations(
        add_nodes=add_nodes,
        remove_nodes=remove_nodes,
        connect=connect,
        disconnect=disconnect,
    )


def load_plan_file(path: Path) -> Dict[str, object]:
    import json

    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _string_list(value: object) -> List[str]:
    return [str(item) for item in value or []]


def _normalize_connection_block(value: object) -> List[Tuple[str, str, bool]]:
    return [parse_connection_entry(item) for item in value or []]


__all__ = ["apply_plan_dict", "load_plan_file"]
