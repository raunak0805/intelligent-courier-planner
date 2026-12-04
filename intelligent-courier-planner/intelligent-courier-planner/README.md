# Intelligent Courier Planning System

A modular Python prototype that integrates **Merge Sort**, **0/1 Knapsack Dynamic Programming**, **Dijkstra’s Shortest Path Algorithm**, and **Nearest-Neighbor TSP Approximation (with 2-Opt refinement)** to automate package prioritization, vehicle cargo loading, and multi-stop route planning.

---

## 1. System Architecture & Pipeline Design (Phase 1)

```text
+--------------------+     +--------------------+     +-----------------------+     +------------------------+
|  Raw Parcel List   | --> |     Merge Sort     | --> | 0/1 Knapsack (DP)     | --> | Dijkstra + NN-TSP      |
|  (Weight, Value,   |     |  O(N log N) Stable |     | O(N * W) Exact Optimal|     | O(K(V+E)logV + K^2)    |
|  Deadline, Prio)   |     |  Prioritization    |     | Cargo Selection       |     | Ordered Delivery Tour  |
+--------------------+     +--------------------+     +-----------------------+     +------------------------+
```

### Data Model & Algorithm Justification
* **Parcel Entity (`Parcel`)**: Stores `parcel_id`, `destination`, `weight` (kg), `value` ($), `deadline` (hours), and `priority` (`1`=Express, `2`=Standard, `3`=Economy).
* **City Road Network (`CityGraph`)**: Undirected, positively weighted graph represented as an **adjacency list** (`dict[str, list[tuple[str, float]]]`), achieving $O(V + E)$ memory efficiency on sparse street networks.
* **Why Merge Sort?** Guarantees $O(N \log N)$ worst-case runtime (avoiding Quick Sort's $O(N^2)$ degradation) and **stability**, preserving FIFO arrival order when priority, deadline, and value tie.
* **Why 0/1 Knapsack DP?** Packages are indivisible. Dynamic programming guarantees the exact maximum-value cargo subset within truck capacity $W$, filtering out unserved destinations before routing begins.
* **Why Dijkstra + Nearest-Neighbor TSP?** Road weights are non-negative, making binary-heap Dijkstra optimal for exact shortest paths between active stops. Because exact TSP is NP-hard ($O(K!)$), Nearest-Neighbor TSP followed by **2-Opt local search** produces near-optimal tours in polynomial time.

---

## 2. Repository Structure

```text
intelligent-courier-planner/
├── README.md                     # Complete documentation & Capstone report
├── requirements.txt              # Python dependencies
├── main.py                       # End-to-end runner & artifact generator
├── test_courier_planner.py       # Automated unit test suite
├── src/
│   ├── __init__.py
│   ├── models.py                 # Phase 1: Parcel & CityGraph models
│   ├── algorithms.py             # Phases 2 & 3: Merge Sort, Knapsack DP, Dijkstra, TSP
│   └── benchmark.py              # Phase 4: Scaling tests & runtime chart generator
└── results/
    ├── execution_trace.txt       # Pre-generated full execution trace
    └── runtime_scaling.png       # Pre-generated runtime benchmark chart
```

---

## 3. How to Run

### Prerequisites
```bash
pip install -r requirements.txt
```

### Execute Full System & Benchmarks
```bash
python main.py
```
Running `main.py` automatically:
1. Prints the step-by-step execution trace for Phases 1–3 and exports it to `results/execution_trace.txt`.
2. Runs Phase 4 scaling benchmarks across Small, Medium, Large, and X-Large datasets and generates `results/runtime_scaling.png`.

### Run Automated Unit Tests
```bash
python -m unittest test_courier_planner.py
```

---

## 4. Verification Output (Phases 2 & 3)

On the 8-parcel / 20 kg reference scenario (`Depot` + 6 customer nodes `C1`–`C6`):

* **Optimal Packing Plan (`20 / 20 kg`, Total Value = `$175`):**
  * `P03` (`Dest: C6`, `8 kg`, `$70`)
  * `P07` (`Dest: C6`, `4 kg`, `$40`) — *Consolidates two deliveries at `C6`*
  * `P01` (`Dest: C4`, `6 kg`, `$50`)
  * `P08` (`Dest: C2`, `2 kg`, `$15`)
* **All-Pairs Shortest Distances via Dijkstra (km):**

| From \ To | Depot | C2 | C4 | C6 |
| :--- | :---: | :---: | :---: | :---: |
| **Depot** | 0.0 | 6.0 | 11.0 | 16.0 |
| **C2** | 6.0 | 0.0 | 10.0 | 11.0 |
| **C4** | 11.0 | 10.0 | 0.0 | 7.0 |
| **C6** | 16.0 | 11.0 | 7.0 | 0.0 |

* **Final Delivery Route:**
  * **Stop Sequence:** `Depot -> C2 -> C4 -> C6 -> Depot`
  * **Expanded Road Path:** `Depot -> C2 -> C1 -> C4 -> C5 -> C6 -> C3 -> C2 -> Depot`
  * **Total Distance:** `39.00 km`

---

## 5. Complexity & Optimization Analysis (Phase 4)

| Stage | Algorithm | Time Complexity | Space Complexity | Scaling Behavior |
| :--- | :--- | :--- | :--- | :--- |
| Prioritization | Merge Sort | $O(N \log N)$ | $O(N)$ | Sub-millisecond up to thousands of parcels |
| Cargo Packing | 0/1 Knapsack DP | $O(N \cdot W)$ | $O(N \cdot W)$ | Grows linearly with both parcel count $N$ and capacity $W$ |
| Shortest Paths | Dijkstra (Min-Heap) | $O(K (V + E) \log V)$ | $O(V + E)$ | Scales with active stops $K$ and road network size |
| Tour Routing | NN-TSP + 2-Opt | $O(K^2)$ | $O(K^2)$ | Fast polynomial heuristic; 2-Opt eliminates crossing edges |

![Runtime Scaling Chart](results/runtime_scaling.png)

### Future Optimization Improvements
1. **GCD Weight Scaling for DP:** Divide all item weights and truck capacity $W$ by $\gcd(w_1, \dots, w_n, W)$ to compress the DP table when weights are measured in fine units (e.g., grams).
2. **A\* Search with Spatial Heuristics:** When intersections carry GPS coordinates, A\* pruning reduces shortest-path node expansions by 40–60% compared to unguided Dijkstra.
3. **Multi-Vehicle Capacitated Routing (CVRP):** Extend the single-truck pipeline by iteratively running Knapsack + TSP on remaining unpacked parcels to dispatch a fleet of vehicles.
