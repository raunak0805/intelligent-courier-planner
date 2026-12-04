"""
Phase 4: Performance Scaling Benchmark & Visualization Chart Generator.
"""

import os
import random
import time
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .algorithms import (
    knapsack_pack_parcels,
    merge_sort_parcels,
    nearest_neighbor_tsp,
)
from .models import CityGraph, Parcel


def generate_synthetic_dataset(
    num_parcels: int,
    num_nodes: int,
    seed: int = 42
) -> Tuple[CityGraph, List[Parcel]]:
    """Builds a guaranteed-connected random road graph and parcel manifest."""
    rng = random.Random(seed)
    graph = CityGraph()
    nodes = ["Depot"] + [f"C{i}" for i in range(1, num_nodes)]

    # Spanning tree backbone guarantees connectivity
    for i in range(1, num_nodes):
        parent = nodes[rng.randint(0, i - 1)]
        graph.add_edge(parent, nodes[i], round(rng.uniform(1.5, 12.0), 1))

    # Add cross-streets (~1.5x extra edges)
    for _ in range(int(num_nodes * 1.5)):
        u, v = rng.sample(nodes, 2)
        if u != v:
            graph.add_edge(u, v, round(rng.uniform(2.0, 18.0), 1))

    parcels = [
        Parcel(
            parcel_id=f"P{i:04d}",
            destination=rng.choice(nodes[1:]),
            weight=rng.randint(1, 20),
            value=rng.randint(15, 120),
            deadline=rng.randint(1, 24),
            priority=rng.randint(1, 3),
        )
        for i in range(num_parcels)
    ]
    return graph, parcels


def run_scaling_benchmarks(output_dir: str = "results") -> List[Dict[str, float]]:
    """Benchmarks Merge Sort, 0/1 Knapsack DP, and Routing across 4 dataset sizes."""
    os.makedirs(output_dir, exist_ok=True)

    tiers = [
        ("Small",   20,   60,   12),
        ("Medium",  150,  300,  45),
        ("Large",   600,  900,  120),
        ("X-Large", 1500, 1800, 250),
    ]

    records: List[Dict[str, float]] = []

    print("\n" + "=" * 82)
    print("PHASE 4: PERFORMANCE TESTING & RUNTIME SCALING BENCHMARK")
    print("=" * 82)
    print(
        f"{'Tier':<9} {'Parcels':<9} {'Cap(W)':<8} {'Nodes':<7} "
        f"{'Sort(ms)':<11} {'DP(ms)':<11} {'Route(ms)':<11} {'Total(ms)':<10}"
    )
    print("-" * 82)

    for label, n_parcels, capacity, n_nodes in tiers:
        graph, parcels = generate_synthetic_dataset(n_parcels, n_nodes)

        t0 = time.perf_counter()
        sorted_p = merge_sort_parcels(parcels)
        t1 = time.perf_counter()

        packed_p, _, _ = knapsack_pack_parcels(sorted_p, capacity)
        t2 = time.perf_counter()

        stops = [p.destination for p in packed_p]
        nearest_neighbor_tsp(graph, "Depot", stops, apply_two_opt=True)
        t3 = time.perf_counter()

        sort_ms = (t1 - t0) * 1000
        dp_ms = (t2 - t1) * 1000
        route_ms = (t3 - t2) * 1000
        total_ms = (t3 - t0) * 1000

        records.append({
            "tier": label,
            "parcels": n_parcels,
            "capacity": capacity,
            "nodes": n_nodes,
            "sort_ms": sort_ms,
            "dp_ms": dp_ms,
            "route_ms": route_ms,
            "total_ms": total_ms,
        })

        print(
            f"{label:<9} {n_parcels:<9} {capacity:<8} {n_nodes:<7} "
            f"{sort_ms:<11.3f} {dp_ms:<11.3f} {route_ms:<11.3f} {total_ms:<10.3f}"
        )

    _save_runtime_chart(records, os.path.join(output_dir, "runtime_scaling.png"))
    return records


def _save_runtime_chart(records: List[Dict[str, float]], filepath: str) -> None:
    """Generates a grouped comparison chart of step runtimes for Phase 4 evidence."""
    labels = [f"{r['tier']}\n(N={r['parcels']}, W={r['capacity']})" for r in records]
    sort_vals = [r["sort_ms"] for r in records]
    dp_vals = [r["dp_ms"] for r in records]
    route_vals = [r["route_ms"] for r in records]

    x = range(len(labels))
    width = 0.26

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([i - width for i in x], sort_vals, width, label="Merge Sort O(N log N)", color="#2b6cb0")
    ax.bar(x, dp_vals, width, label="0/1 Knapsack DP O(N·W)", color="#dd6b20")
    ax.bar([i + width for i in x], route_vals, width, label="Dijkstra + TSP Routing", color="#2f855a")

    ax.set_ylabel("Execution Time (milliseconds)")
    ax.set_title("Intelligent Courier Planner — Runtime Scaling Across Dataset Sizes")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(filepath, dpi=150)
    plt.close(fig)
    print(f"\n[SAVED] Benchmark chart exported to: {filepath}")
