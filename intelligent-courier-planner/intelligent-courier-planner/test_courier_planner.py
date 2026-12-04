"""
Automated Unit Tests verifying correctness of all four core algorithms.
Run with: python -m unittest test_courier_planner.py
"""

import unittest

from src.algorithms import (
    dijkstra_shortest_paths,
    knapsack_pack_parcels,
    merge_sort_parcels,
    nearest_neighbor_tsp,
)
from src.models import CityGraph, Parcel


class TestCourierPlanner(unittest.TestCase):

    def test_merge_sort_stability_and_order(self):
        parcels = [
            Parcel("P1", "C1", 5, 20, deadline=5, priority=2),
            Parcel("P2", "C2", 3, 50, deadline=2, priority=1),
            Parcel("P3", "C3", 4, 20, deadline=5, priority=2),  # Ties with P1
            Parcel("P4", "C4", 2, 80, deadline=2, priority=1),  # Higher value than P2
        ]
        sorted_list = merge_sort_parcels(parcels)
        ids = [p.parcel_id for p in sorted_list]
        # P4 before P2 (higher value), P1 before P3 (stability preserved)
        self.assertEqual(ids, ["P4", "P2", "P1", "P3"])

    def test_knapsack_exact_optimality(self):
        # Classic trap where greedy value-per-weight fails:
        # Item A: w=6, v=30 (5.0/kg); Item B: w=5, v=20 (4.0/kg); Item C: w=5, v=20 (4.0/kg)
        # Capacity = 10 -> Optimal is B + C (w=10, v=40), NOT A (w=6, v=30)
        parcels = [
            Parcel("A", "C1", weight=6, value=30, deadline=4, priority=1),
            Parcel("B", "C2", weight=5, value=20, deadline=4, priority=1),
            Parcel("C", "C3", weight=5, value=20, deadline=4, priority=1),
        ]
        chosen, total_val, _ = knapsack_pack_parcels(parcels, max_capacity=10)
        self.assertEqual(total_val, 40)
        self.assertEqual({p.parcel_id for p in chosen}, {"B", "C"})

    def test_dijkstra_shortest_path(self):
        g = CityGraph()
        g.add_edge("Depot", "A", 10.0)
        g.add_edge("Depot", "B", 3.0)
        g.add_edge("B", "A", 4.0)  # Shorter detour: 3 + 4 = 7 < 10
        dists, _ = dijkstra_shortest_paths(g, "Depot")
        self.assertAlmostEqual(dists["A"], 7.0)

    def test_tsp_closed_tour_visits_all_stops(self):
        g = CityGraph()
        g.add_edge("Depot", "C1", 2.0)
        g.add_edge("C1", "C2", 3.0)
        g.add_edge("C2", "C3", 4.0)
        g.add_edge("C3", "Depot", 5.0)
        tour, _, total_dist, _ = nearest_neighbor_tsp(g, "Depot", ["C1", "C3", "C2"])
        self.assertEqual(tour[0], "Depot")
        self.assertEqual(tour[-1], "Depot")
        self.assertEqual(set(tour), {"Depot", "C1", "C2", "C3"})
        self.assertAlmostEqual(total_dist, 14.0)


if __name__ == "__main__":
    unittest.main()
