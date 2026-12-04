"""
Phase 1: Core Data Structures & Weighted Road Network Representation.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class Parcel:
    """Represents a delivery package with weight, value, deadline, and priority."""
    parcel_id: str
    destination: str
    weight: int       # Positive integer weight (kg) for 0/1 Knapsack DP indexing
    value: int        # Revenue / utility score
    deadline: int     # Hours remaining until SLA deadline (smaller = more urgent)
    priority: int     # 1 = Express, 2 = Standard, 3 = Economy

    def sort_key(self) -> Tuple[int, int, int]:
        """Composite key: Priority ascending, Deadline ascending, Value descending."""
        return (self.priority, self.deadline, -self.value)


class CityGraph:
    """Undirected, positively weighted city road network using an adjacency list."""

    def __init__(self) -> None:
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, node: str) -> None:
        if node not in self.adj:
            self.adj[node] = []

    def add_edge(self, u: str, v: str, distance: float) -> None:
        if distance < 0:
            raise ValueError("Dijkstra's algorithm requires non-negative edge weights.")
        self.add_node(u)
        self.add_node(v)
        self.adj[u].append((v, distance))
        self.adj[v].append((u, distance))

    @property
    def vertices(self) -> List[str]:
        return list(self.adj.keys())

    @property
    def edge_count(self) -> int:
        return sum(len(neighbors) for neighbors in self.adj.values()) // 2
