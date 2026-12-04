"""
Phase 5: End-to-End Execution Runner & Trace Generator.
Runs the complete Intelligent Courier Planning System on a reference scenario,
saves execution traces to `results/execution_trace.txt`, and executes Phase 4 benchmarks.
"""

import os
from typing import List, Tuple

from src.algorithms import (
    knapsack_pack_parcels,
    merge_sort_parcels,
    nearest_neighbor_tsp,
)
from src.benchmark import run_scaling_benchmarks
from src.models import CityGraph, Parcel


def build_reference_scenario() -> Tuple[CityGraph, List[Parcel], int]:
    """Constructs a 7-location city road network and an 8-parcel manifest."""
    city = CityGraph()
    roads = [
        ("Depot", "C1", 4.0), ("Depot", "C2", 6.0), ("Depot", "C3", 10.0),
        ("C1", "C2", 3.0),    ("C1", "C4", 7.0),    ("C2", "C3", 5.0),
        ("C2", "C5", 8.0),    ("C3", "C5", 4.0),    ("C3", "C6", 6.0),
        ("C4", "C5", 2.0),    ("C5", "C6", 5.0),
    ]
    for u, v, dist in roads:
        city.add_edge(u, v, dist)

    parcels = [
        Parcel("P01", "C4", weight=6, value=50, deadline=4,  priority=1),
        Parcel("P02", "C2", weight=4, value=30, deadline=6,  priority=2),
        Parcel("P03", "C6", weight=8, value=70, deadline=3,  priority=1),
        Parcel("P04", "C1", weight=3, value=25, deadline=8,  priority=3),
        Parcel("P05", "C5", weight=5, value=45, deadline=4,  priority=1),
        Parcel("P06", "C3", weight=7, value=55, deadline=5,  priority=2),
        Parcel("P07", "C6", weight=4, value=40, deadline=3,  priority=1),
        Parcel("P08", "C2", weight=2, value=15, deadline=10, priority=3),
    ]
    truck_capacity = 20  # kg
    return city, parcels, truck_capacity


def execute_pipeline(results_dir: str = "results") -> str:
    lines: List[str] = []

    def log(text: str = "") -> None:
        print(text)
        lines.append(text)

    log("=" * 76)
    log("INTELLIGENT COURIER PLANNING SYSTEM — COMPLETE EXECUTION TRACE")
    log("=" * 76)

    city, parcels, capacity = build_reference_scenario()
    log("\n[PHASE 1] NETWORK & MANIFEST SUMMARY")
    log(f"  City Graph       : {len(city.vertices)} nodes, {city.edge_count} bidirectional roads")
    log(f"  Incoming Parcels : {len(parcels)} packages | Vehicle Max Capacity: {capacity} kg")

    # Phase 2A: Merge Sort
    sorted_parcels = merge_sort_parcels(parcels)
    log("\n[PHASE 2A] PACKAGE PRIORITIZATION (Merge Sort: Priority -> Deadline -> Value)")
    log(f"  {'ID':<6} {'Dest':<6} {'Prio':<6} {'Deadline(h)':<13} {'Weight(kg)':<12} {'Value($)':<8}")
    log("  " + "-" * 55)
    for p in sorted_parcels:
        log(f"  {p.parcel_id:<6} {p.destination:<6} {p.priority:<6} {p.deadline:<13} {p.weight:<12} {p.value:<8}")

    # Phase 2B: 0/1 Knapsack DP
    selected, max_val, dp_table = knapsack_pack_parcels(sorted_parcels, capacity, return_table=True)
    loaded_weight = sum(p.weight for p in selected)
    log(f"\n[PHASE 2B] OPTIMIZED PACKING PLAN (0/1 Knapsack DP | Capacity = {capacity} kg)")
    for p in selected:
        log(f"  -> Load {p.parcel_id} | Dest: {p.destination} | Weight: {p.weight} kg | Value: ${p.value}")
    log(f"  Total Weight Loaded : {loaded_weight} / {capacity} kg")
    log(f"  Total Cargo Value   : ${max_val}")
    log(f"  DP Matrix Size      : {len(dp_table)} x {len(dp_table[0])} (Optimal DP[{len(sorted_parcels)}][{capacity}] = {dp_table[-1][-1]})")

    # Phase 3: Dijkstra & Nearest-Neighbor TSP
    active_stops = [p.destination for p in selected]
    stop_seq, full_path, total_km, dist_matrix = nearest_neighbor_tsp(
        city, depot="Depot", delivery_stops=active_stops, apply_two_opt=True
    )

    log("\n[PHASE 3A] ALL-PAIRS SHORTEST PATH MATRIX (Dijkstra's Algorithm)")
    header = "  From\\To | " + " ".join(f"{node:>6}" for node in dist_matrix.keys())
    log(header)
    log("  " + "-" * (len(header) - 2))
    for src, row in dist_matrix.items():
        row_vals = " ".join(f"{val:>6.1f}" for val in row.values())
        log(f"  {src:<7} | {row_vals}")

    log("\n[PHASE 3B] ORDERED DELIVERY ROUTE (Nearest-Neighbor TSP + 2-Opt)")
    log(f"  Unique Active Stops : {sorted(list(set(active_stops)))}")
    log(f"  Stop Visit Order    : {' -> '.join(stop_seq)}")
    log(f"  Full Road Traversal : {' -> '.join(full_path)}")
    log(f"  Total Route Length  : {total_km:.2f} km")

    os.makedirs(results_dir, exist_ok=True)
    trace_path = os.path.join(results_dir, "execution_trace.txt")
    with open(trace_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n[SAVED] Execution trace exported to: {trace_path}")

    return trace_path


if __name__ == "__main__":
    execute_pipeline(results_dir="results")
    run_scaling_benchmarks(output_dir="results")
