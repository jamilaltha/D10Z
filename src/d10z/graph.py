"""Core graph primitives for precision connection work."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Mapping, MutableMapping, Sequence, Set, Tuple


@dataclass
class Graph:
    """Simple adjacency-list graph with strict validation."""

    adjacency: MutableMapping[str, Set[str]] = field(default_factory=dict)

    def add_node(self, name: str) -> None:
        """Add a node if it does not exist."""
        key = self._normalize_name(name)
        if key not in self.adjacency:
            self.adjacency[key] = set()

    def remove_node(self, name: str) -> None:
        key = self._normalize_name(name)
        if key not in self.adjacency:
            raise ValueError(f"Node '{key}' does not exist.")
        self.adjacency.pop(key)
        for neighbors in self.adjacency.values():
            neighbors.discard(key)

    def add_connection(self, source: str, target: str, *, bidirectional: bool = True) -> None:
        src = self._normalize_name(source)
        tgt = self._normalize_name(target)
        if src == tgt:
            raise ValueError("Cannot create self-connections.")
        self.add_node(src)
        self.add_node(tgt)
        self.adjacency[src].add(tgt)
        if bidirectional:
            self.adjacency[tgt].add(src)

    def remove_connection(self, source: str, target: str, *, bidirectional: bool = True) -> None:
        src = self._normalize_name(source)
        tgt = self._normalize_name(target)
        self._require_node(src)
        self._require_node(tgt)
        self._remove_edge(src, tgt)
        if bidirectional:
            self._remove_edge(tgt, src)

    def neighbors(self, name: str) -> List[str]:
        key = self._normalize_name(name)
        self._require_node(key)
        return sorted(self.adjacency[key])

    def has_connection(self, source: str, target: str) -> bool:
        src = self._normalize_name(source)
        tgt = self._normalize_name(target)
        if src not in self.adjacency:
            return False
        return tgt in self.adjacency[src]

    def apply_operations(
        self,
        *,
        add_nodes: Iterable[str] | None = None,
        remove_nodes: Iterable[str] | None = None,
        connect: Iterable[Tuple[str, str, bool]] | None = None,
        disconnect: Iterable[Tuple[str, str, bool]] | None = None,
    ) -> None:
        for name in add_nodes or ():
            self.add_node(name)
        for source, target, bidirectional in connect or ():
            self.add_connection(source, target, bidirectional=bidirectional)
        for source, target, bidirectional in disconnect or ():
            self.remove_connection(source, target, bidirectional=bidirectional)
        for name in remove_nodes or ():
            self.remove_node(name)

    def to_dict(self) -> Dict[str, List[str]]:
        return {node: sorted(neighbors) for node, neighbors in sorted(self.adjacency.items())}

    def copy(self) -> "Graph":
        return Graph({node: set(neighbors) for node, neighbors in self.adjacency.items()})

    def _remove_edge(self, source: str, target: str) -> None:
        if target not in self.adjacency[source]:
            raise ValueError(f"Connection {source}->{target} does not exist.")
        self.adjacency[source].remove(target)

    def _require_node(self, name: str) -> None:
        if name not in self.adjacency:
            raise ValueError(f"Node '{name}' does not exist.")

    @staticmethod
    def _normalize_name(name: str) -> str:
        normalized = name.strip()
        if not normalized:
            raise ValueError("Node names cannot be empty or whitespace.")
        return normalized


def parse_connection_entry(entry: str | Sequence[str] | Mapping[str, object]) -> Tuple[str, str, bool]:
    """Normalize multiple connection declaration shapes into a tuple."""
    if isinstance(entry, str):
        if "->" in entry:
            source, target = entry.split("->", 1)
            return source.strip(), target.strip(), False
        if ":" in entry:
            source, target = entry.split(":", 1)
            return source.strip(), target.strip(), True
        raise ValueError(
            "Connection strings must use 'source:target' for bidirectional or 'source->target' for directed entries."
        )
    if isinstance(entry, Mapping):
        try:
            source = str(entry["source"])  # type: ignore[index]
            target = str(entry["target"])  # type: ignore[index]
        except KeyError as exc:  # pragma: no cover - defensive
            raise ValueError("Mapping entries require 'source' and 'target' keys.") from exc
        bidirectional = bool(entry.get("bidirectional", True))
        return source, target, bidirectional
    if isinstance(entry, Sequence) and len(entry) in (2, 3):
        source, target = entry[0], entry[1]
        bidirectional = True if len(entry) == 2 else bool(entry[2])
        return str(source), str(target), bidirectional
    raise ValueError("Unsupported connection entry format.")
