"""
Phases 2 & 3: Core Algorithmic Engine
- Merge Sort (O(N log N)) for stable parcel prioritization
- 0/1 Knapsack Dynamic Programming (O(N * W)) for optimal cargo loading
- Dijkstra's Algorithm (O((V + E) log V)) for shortest road paths
- Nearest-Neighbor TSP Approximation (O(K^2)) + 2-Opt Refinement for route planning
"""

import heapq
import math
from typing import Dict, List, Optional, Tuple

from .models import CityGraph, Parcel


# ==============================================================================
# PHASE 2A: PACKAGE PRIORITIZATION (STABLE MERGE SORT)
# ==============================================================================

def merge_sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """
    Sorts parcels in O(N log N) worst-case time using Merge Sort.
    Preserves relative FIFO arrival order on ties via <= comparison.
    """
    if len(parcels) <= 1:
        return list(parcels)

    mid = len(parcels) // 2
    left = merge_sort_parcels(parcels[:mid])
    right = merge_sort_parcels(parcels[mid:])
    return _merge(left, right)


def _merge(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
    merged: List[Parcel] = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i].sort_key() <= right[j].sort_key():
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# ==============================================================================
# PHASE 2B: BOX FILLING / CARGO SELECTION (0/1 KNAPSACK DYNAMIC PROGRAMMING)
# ==============================================================================

def knapsack_pack_parcels(
    sorted_parcels: List[Parcel],
    max_capacity: int,
    return_table: bool = False
) -> Tuple[List[Parcel], int, Optional[List[List[int]]]]:
    """
    Selects the exact subset of parcels maximizing total delivery value without
    exceeding vehicle weight capacity W.

    Time Complexity:  O(N * W)
    Space Complexity: O(N * W)
    """
    if max_capacity < 0:
        raise ValueError("Vehicle capacity cannot be negative.")

    n = len(sorted_parcels)
    dp: List[List[int]] = [[0] * (max_capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        item = sorted_parcels[i - 1]
        for w in range(max_capacity + 1):
            if item.weight <= w:
                include_val = item.value + dp[i - 1][w - item.weight]
                exclude_val = dp[i - 1][w]
                dp[i][w] = max(include_val, exclude_val)
            else:
                dp[i][w] = dp[i - 1][w]

    # Backtrack through DP table to recover chosen items
    selected: List[Parcel] = []
    rem_w = max_capacity
    for i in range(n, 0, -1):
        if dp[i][rem_w] != dp[i - 1][rem_w]:
            chosen = sorted_parcels[i - 1]
            selected.append(chosen)
            rem_w -= chosen.weight

    selected.reverse()
    return selected, dp[n][max_capacity], (dp if return_table else None)


# ==============================================================================
# PHASE 3A: SHORTEST PATHS (DIJKSTRA'S ALGORITHM)
# ==============================================================================

def dijkstra_shortest_paths(
    graph: CityGraph,
    start: str
) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    """
    Computes single-source shortest paths using a binary min-heap priority queue.
    Time Complexity: O((V + E) log V)
    """
    if start not in graph.adj:
        raise KeyError(f"Start node '{start}' does not exist in CityGraph.")

    distances: Dict[str, float] = {node: math.inf for node in graph.vertices}
    previous: Dict[str, Optional[str]] = {node: None for node in graph.vertices}
    distances[start] = 0.0

    pq: List[Tuple[float, str]] = [(0.0, start)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for neighbor, weight in graph.adj[u]:
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = u
                heapq.heappush(pq, (new_dist, neighbor))

    return distances, previous


def reconstruct_road_path(
    previous: Dict[str, Optional[str]],
    start: str,
    target: str
) -> List[str]:
    """Reconstructs the exact sequence of intermediate intersections from start to target."""
    path: List[str] = []
    curr: Optional[str] = target
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = previous[curr]
    path.reverse()
    return path if path and path[0] == start else []


# ==============================================================================
# PHASE 3B: ROUTE APPROXIMATION (NEAREST-NEIGHBOR TSP + OPTIONAL 2-OPT)
# ==============================================================================

def nearest_neighbor_tsp(
    graph: CityGraph,
    depot: str,
    delivery_stops: List[str],
    apply_two_opt: bool = True
) -> Tuple[List[str], List[str], float, Dict[str, Dict[str, float]]]:
    """
    Constructs a closed delivery tour starting and ending at `depot` over all
    unique `delivery_stops` using Dijkstra all-pairs shortest distances and
    Nearest-Neighbor TSP approximation (with optional 2-Opt local refinement).
    """
    unique_stops = sorted(list(set(delivery_stops) - {depot}))
    active_nodes = [depot] + unique_stops

    # Compute shortest-path distance matrix across all active stops
    dist_matrix: Dict[str, Dict[str, float]] = {}
    prev_matrix: Dict[str, Dict[str, Optional[str]]] = {}
    for node in active_nodes:
        dists, prevs = dijkstra_shortest_paths(graph, node)
        dist_matrix[node] = {target: dists[target] for target in active_nodes}
        prev_matrix[node] = prevs

    # Greedy Nearest-Neighbor construction
    unvisited = set(unique_stops)
    current = depot
    tour = [depot]

    while unvisited:
        next_stop = min(unvisited, key=lambda candidate: dist_matrix[current][candidate])
        if math.isinf(dist_matrix[current][next_stop]):
            raise ValueError(f"Stop '{next_stop}' is unreachable from '{current}'.")
        tour.append(next_stop)
        unvisited.remove(next_stop)
        current = next_stop

    if math.isinf(dist_matrix[current][depot]):
        raise ValueError(f"Depot '{depot}' is unreachable from '{current}'.")
    tour.append(depot)

    # Optional 2-Opt local search to uncross intersecting tour edges
    if apply_two_opt and len(tour) > 4:
        tour = _two_opt_refine(tour, dist_matrix)

    # Calculate total tour distance and expand full intermediate road path
    total_distance = sum(
        dist_matrix[tour[i]][tour[i + 1]] for i in range(len(tour) - 1)
    )

    full_road_path: List[str] = [depot]
    for i in range(len(tour) - 1):
        u, v = tour[i], tour[i + 1]
        leg = reconstruct_road_path(prev_matrix[u], u, v)
        full_road_path.extend(leg[1:])

    return tour, full_road_path, total_distance, dist_matrix


def _two_opt_refine(
    tour: List[str],
    dist_matrix: Dict[str, Dict[str, float]]
) -> List[str]:
    """Iteratively reverses sub-segments whenever doing so strictly reduces tour length."""
    best_tour = list(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best_tour) - 2):
            for j in range(i + 1, len(best_tour) - 1):
                a, b = best_tour[i - 1], best_tour[i]
                c, d = best_tour[j], best_tour[j + 1]
                current_cost = dist_matrix[a][b] + dist_matrix[c][d]
                swapped_cost = dist_matrix[a][c] + dist_matrix[b][d]
                if swapped_cost + 1e-9 < current_cost:
                    best_tour[i:j + 1] = reversed(best_tour[i:j + 1])
                    improved = True
    return best_tour
