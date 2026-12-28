"""路径、供需、选址、枢纽失效、空间相关和车辆路径。节点编号从 0 开始。"""
from __future__ import annotations

from itertools import combinations
from math import comb

import networkx as nx
import numpy as np

from ._common import count, mat, real, require, rng, square, vec


def _graph(n, edges, directed, positive):
    count(n, "n")
    require(isinstance(directed, bool), "directed 必须为 true 或 false。")
    G = nx.DiGraph() if directed else nx.Graph()
    G.add_nodes_from(range(n))
    for u, v, w in edges:
        u, v = count(u, "u", 0), count(v, "v", 0)
        require(u < n and v < n and u != v, "边必须连接两个不同且有效的节点。")
        require(not G.has_edge(u, v), "重复边应先统一成本或改用多重图。")
        G.add_edge(u, v, weight=real(w, "weight", 0, positive=positive))
    return G


def shortest_path(n, edges, source, target, directed=True, closed_edges=None):
    """edges 每行 [u,v,成本]。可选封路清单每行 [u,v]。未连通返回 null。"""
    G = _graph(n, edges, directed, positive=False)
    require(count(source, "source", 0) < n and count(target, "target", 0) < n, "起点或终点越界。")
    for u, v in closed_edges or []:
        require(G.has_edge(u, v), "封路清单中有不存在的边。")
        G.remove_edge(u, v)
    try:
        distance, path = nx.single_source_dijkstra(G, source, target=target, weight="weight")
    except nx.NetworkXNoPath:
        return {"reachable": False, "path": [], "cost": None}
    return {"reachable": True, "path": path, "cost": distance,
            "edge_costs": [G[u][v]["weight"] for u, v in zip(path, path[1:])]}


def flow(demand, edges):
    """demand 中负数是供应，正数是需求。edges 每行 [起点,终点,整数量上限,整数单位成本]。"""
    demand = vec(demand, "demand", integer=True)
    require(sum(map(int, demand)) == 0, "供需总量必须平衡。")
    G = nx.DiGraph()
    for i, d in enumerate(demand):
        G.add_node(i, demand=int(d))
    for u, v, cap, cost in edges:
        u, v = count(u, "u", 0), count(v, "v", 0)
        require(u in G and v in G and u != v and not G.has_edge(u, v), "请检查线路端点和重复线路。")
        require(real(cost, "cost").is_integer(), "单位费用需要是整数，例如可换算到分。")
        G.add_edge(u, v, capacity=count(cap, "capacity", 0), weight=int(cost))
    try:
        objective, quantities = nx.network_simplex(G)
    except nx.NetworkXUnfeasible as exc:
        raise ValueError("当前线路或容量不足以满足全部需求。") from exc
    balance = np.zeros(len(demand), dtype=int)
    routes = []
    for u, v, cap, cost in edges:
        quantity = quantities[u][v]
        require(0 <= quantity <= cap, "求解器结果违反线路容量。")
        balance[u] -= quantity
        balance[v] += quantity
        routes.append({"from": u, "to": v, "quantity": quantity,
                       "remaining_capacity": cap-quantity, "cost": cost*quantity})
    require(np.array_equal(balance, demand), "结果与净需求不符。")
    require(objective == sum(r["cost"] for r in routes), "费用核算不一致。")
    return {"total_cost": objective, "flows": routes, "net_inflow": balance}


def facility(distance, weights, p, max_combinations=200000):
    """小规模无容量 p-中位，距离矩阵的行是需求点，列是候选设施。"""
    D = mat(distance, "distance", nonnegative=True)
    w = vec(weights, "weights", length=len(D), nonnegative=True)
    require(w.sum() > 0, "需求总量必须为正。")
    count(p, "p")
    require(p <= D.shape[1], "开放数大于候选站数。")
    total = comb(D.shape[1], p)
    require(total <= count(max_combinations, "max_combinations"),
            f"需穷举 {total} 组。请改用整数规划，或评估耗时后提高 max_combinations。")
    best = np.inf
    ties = 0
    for subset in combinations(range(D.shape[1]), p):
        idx = list(subset)
        objective = w @ D[:, idx].min(axis=1)
        if objective < best:
            best, chosen, ties = objective, idx, 1
        elif objective == best:
            ties += 1
    assignment = np.array(chosen)[np.argmin(D[:, chosen], axis=1)]
    distances = D[np.arange(len(D)), assignment]
    return {"open": chosen, "assigned_to": assignment, "distances": distances,
            "weighted_sum": best, "weighted_mean": best/w.sum(),
            "max_distance": distances.max(), "examined": total, "n_tied_optima": ties}


def network(n, edges, remove=None):
    """无向正权网络的介数和删点试验。在相同剩余节点对上比较，断连节点对的效率记 0。"""
    G = _graph(n, edges, False, positive=True)
    scores = nx.betweenness_centrality(G, weight="weight", normalized=True)
    if remove is None:
        remove = [max(scores, key=scores.get)]
    removed = vec(remove, "remove", nonnegative=True, integer=True).tolist()
    require(len(set(removed)) == len(removed) and set(removed) <= set(G), "删除节点无效或重复。")
    residual = G.copy()
    residual.remove_nodes_from(removed)
    require(len(residual) >= 2, "删除后至少应有两个节点可比较。")
    survivors = sorted(residual)
    n_pairs = comb(len(survivors), 2)

    def metrics(graph):
        connected = 0
        reciprocal_distance = 0.
        for i, u in enumerate(survivors[:-1]):
            distances = nx.single_source_dijkstra_path_length(graph, u, weight="weight")
            for v in survivors[i+1:]:
                if v in distances:
                    connected += 1
                    reciprocal_distance += 1 / distances[v]
        return {"connected_pairs": connected, "reachability": connected/n_pairs,
                "efficiency": reciprocal_distance/n_pairs}

    before, after = metrics(G), metrics(residual)
    return {"betweenness": [scores[i] for i in range(n)], "removed": removed,
            "surviving_pairs": n_pairs, "before": before, "after": after,
            "newly_disconnected_pairs": before["connected_pairs"]-after["connected_pairs"]}


def spatial(values, weights, permutations=999, seed=42, row_standardize=True):
    """全局 Moran’s I。双侧统计量为相对置换期望 −1/(n−1) 的绝对偏差。"""
    x = vec(values, "values")
    W = square(weights, "weights", length=len(x), nonnegative=True)
    require(len(x) >= 3 and not np.any(np.diag(W)) and np.sum(W) > 0,
            "至少三个地区，权重对角须为零且至少存在一个邻接关系。")
    require(isinstance(row_standardize, bool), "row_standardize 应为布尔值。")
    row_sums = W.sum(axis=1, keepdims=True)
    if row_standardize:
        W = np.divide(W, row_sums, where=row_sums>0, out=np.zeros_like(W))
    z = x-x.mean()
    require(z @ z > 0, "常量指标无法计算 Moran’s I。")
    factor = len(x)/(W.sum()*(z @ z))

    def moran(a):
        return factor * (a @ W @ a)

    observed, expected = moran(z), -1/(len(x)-1)
    generator = rng(seed)
    reference = np.array([moran(generator.permutation(z))
                          for _ in range(count(permutations, "permutations"))])
    count_extreme = np.sum(np.abs(reference-expected) >= abs(observed-expected)-1e-12)
    return {"moran_i": observed, "null_expectation": expected, "permutations": permutations,
            "p_two_sided": (1+count_extreme)/(permutations+1),
            "isolated_indices": np.flatnonzero(row_sums.ravel() == 0), "seed": seed}


def route(distance, demand, capacity, vehicles):
    """构造容量约束配送路线。0 为仓库，先用首次适应递减分箱，再用最近邻选访问顺序。"""
    D = square(distance, "distance", nonnegative=True)
    d = vec(demand, "demand", nonnegative=True, length=len(D))
    require(len(D) >= 2 and d[0] == 0 and np.allclose(np.diag(D), 0),
            "仓库需求与距离对角线应为零，至少需要一位客户。")
    cap = real(capacity, "capacity", positive=True)
    count(vehicles, "vehicles")
    require(d.max() <= cap, "有单个订单超过车容量，当前设定不允许拆单。")
    require(d.sum() <= cap*vehicles+1e-9, "总运力不足。")
    bins, loads = [], []
    for customer in sorted(range(1, len(d)), key=lambda j: -d[j]):
        index = next((k for k, load in enumerate(loads) if load+d[customer] <= cap+1e-10), None)
        if index is None:
            require(len(bins) < vehicles, "贪心分箱失败，不能据此断定无解。可改用整数分配或专用线路求解器。")
            index = len(bins)
            bins.append([])
            loads.append(0.)
        bins[index].append(customer)
        loads[index] += d[customer]
    routes, trips = [], []
    for members in bins:
        tour = [0]
        left = set(members)
        while left:
            nxt = min(left, key=lambda j: (D[tour[-1], j], j))
            tour.append(nxt)
            left.remove(nxt)
        tour.append(0)
        routes.append(tour)
        trips.append(sum(D[a, b] for a, b in zip(tour, tour[1:])))
    require(sorted(i for path in routes for i in path[1:-1]) == list(range(1, len(d))),
            "存在重复或漏配送客户。")
    return {"routes": routes, "loads": loads, "distances": trips, "total_distance": sum(trips),
            "optimality_certified": False}
