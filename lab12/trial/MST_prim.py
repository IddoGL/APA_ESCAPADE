import sys
from heapq import heappop as POP, heappush as PUSH
"""
Which edge has priority?                Heap tuple ordering
Which vertex starts Prim?               Explicit starting vertex
How are parallel edges distinguished?	Original edge_idx
"""

def prim_mst(
    v_count:int,
    adj_list:list[list[tuple[int, int, int]]],
    start:int = 1
):
    visited = [False] * (v_count + 1)

    mst_edges:list[int] = []
    mst_cost = 0

    visited[start] = True
    visited_count = 1

    # (weight, smaller_endpoint, larger_endpoint, edge_idx, source, destination)
    PQUEUE:list[tuple[int, int, int, int, int, int]] = []

    def add_frontier_edges(src:int):
        for dst, wgh, edge_idx in adj_list[src]:

            if visited[dst]: continue

            # Normalize endpoints for lexicographic ordering.
            if src < dst: a, b = src, dst
            else: a, b = dst, src

            PUSH(PQUEUE, (wgh, a, b, edge_idx, src, dst))

    add_frontier_edges(start)

    while PQUEUE and visited_count < v_count:

        wgh, a, b, edge_idx, src, dst = POP(PQUEUE)

        if visited[dst]: continue

        visited[dst] = True
        visited_count += 1

        mst_edges.append(edge_idx)
        mst_cost += wgh

        add_frontier_edges(dst)

    if visited_count != v_count: return None, []

    return mst_cost, mst_edges


def prim_mst_trace(
    v_count: int,
    adj_list: list[list[tuple[int, int, int]]],
    start: int = 1,
    vertex_labels=None
):
    def name(v):
        if vertex_labels is not None:
            return vertex_labels[v]
        return str(v)

    visited = [False] * (v_count + 1)

    mst_edges = []
    mst_vertices = []
    mst_edge_details = []

    mst_cost = 0

    visited[start] = True
    visited_count = 1
    mst_vertices.append(start)

    # (weight, smaller_endpoint, larger_endpoint,
    #  edge_idx, source, destination)
    PQUEUE = []

    def print_state():
        vertices = ", ".join(name(v) for v in mst_vertices)

        edges = ", ".join(
            f"{name(src)}-{name(dst)} ({wgh})"
            for src, dst, wgh in mst_edge_details
        )

        print(f"  MST_vertex = {{{vertices}}}")
        print(f"  MST_edge   = {{{edges}}}")
        print(f"  MST_cost   = {mst_cost}")

    def add_frontier_edges(src):
        for dst, wgh, edge_idx in adj_list[src]:

            if visited[dst]: continue

            if src < dst: a, b = src, dst
            else: a, b = dst, src

            PUSH(PQUEUE, (wgh, a, b, edge_idx, src, dst))

            print(
                f"    ADD CANDIDATE: "
                f"{name(src)}-{name(dst)} "
                f"(weight={wgh}, idx={edge_idx})"
            )

    # Initialisation
    print("\nINITIALISATION:")
    print(f"Starting vertex: {name(start)}")

    add_frontier_edges(start)
    print_state()

    iteration = 0

    while PQUEUE and visited_count < v_count:

        wgh, a, b, edge_idx, src, dst = POP(PQUEUE)

        print(
            f"\nCONSIDER EDGE: "
            f"{name(src)}-{name(dst)} "
            f"(weight={wgh}, idx={edge_idx})"
        )

        # Ignore stale edges whose destination is already visited.
        if visited[dst]:
            print("  REJECTED: Destination already visited.")
            continue

        # Accept edge and visit new vertex.
        visited[dst] = True
        visited_count += 1

        mst_vertices.append(dst)
        mst_edges.append(edge_idx)
        mst_edge_details.append((src, dst, wgh, edge_idx))

        mst_cost += wgh
        iteration += 1

        print("  SELECTED!")
        print(f"\nITERATION #{iteration}:")

        print_state()

        # Expand the frontier from the newly visited vertex.
        print(f"  Expanding vertex {name(dst)}:")
        add_frontier_edges(dst)

    # Check graph connectivity.
    if visited_count != v_count:
        print("\nDONE: No spanning tree exists (disconnected graph).")
        return None, []

    print("\nDONE! Minimum Spanning Tree constructed.")
    print_state()

    return mst_cost, mst_edges


def int_based_v_e():
    """src dst of vertices and edges are integers"""
    input = sys.stdin.readline

    v_count, e_count = map(int, input().split())
    adj_list:list[list[tuple[int, int, int]]] = [[] for _ in range(v_count + 1)]

    # edge_idx because output is likely going to be a series of edge indeces
    for edge_idx in range(e_count):
        src, dst, wgh = map(int, input().split())
        # edge is not kept separately for now, fused in the adj_list
        adj_list[src].append((dst, wgh, edge_idx))
        adj_list[dst].append((src, wgh, edge_idx))
    
    mst_cost, mst_edges = prim_mst(v_count, adj_list)
    # I can print this


def str_based_v_e():
    """String vertices mapped to integers for efficient processing."""

    def input(): return sys.stdin.readline().rstrip('\r\n')

    v_count, e_count = map(int, input().split())

    # Sort labels so integer IDs preserve lexicographic ordering.
    vertices_str = sorted(input().split())

    v_str_to_int_map: dict[str, int] = {v_str: idx for idx, v_str in enumerate(vertices_str, start=1)}

    # Preserve reverse mapping if vertex labels are needed later.
    v_int_to_str_map = {idx: v_str for v_str, idx in v_str_to_int_map.items()}

    # (src, dst, wgh)
    adj_list: list[list[tuple[int, int, int]]] = [[] for _ in range(v_count + 1)]

    for edge_idx in range(e_count):
        src, dst, wgh = input().split()

        src = v_str_to_int_map[src]
        dst = v_str_to_int_map[dst]
        wgh = int(wgh)

        adj_list[src].append((dst, wgh, edge_idx))
        adj_list[dst].append((src, wgh, edge_idx))

    mst_cost, mst_edges = prim_mst(v_count, adj_list, v_str_to_int_map["A"])

    return mst_cost, mst_edges