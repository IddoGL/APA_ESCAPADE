import sys
"""
Which edge has priority?                Sort tuple ordering
Which vertex starts Kruskal?            N/A (global edge order, no start vertex)
How are parallel edges distinguished?	Original edge_idx
"""


def make_dsu(v_count:int):
    """Disjoint Set Union over vertices 1..v_count (index 0 unused)."""
    parent = list(range(v_count + 1))
    size = [1] * (v_count + 1)

    def find(x:int) -> int:
        # Iterative path compression (no recursion limit issues).
        root = x
        while parent[root] != root: root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def union(x:int, y:int) -> bool:
        rx, ry = find(x), find(y)
        if rx == ry: return False

        # Union by size: attach the smaller tree under the larger.
        if size[rx] < size[ry]: rx, ry = ry, rx
        parent[ry] = rx
        size[rx] += size[ry]
        return True

    return find, union


def sort_edges(edges:list[tuple[int, int, int, int]]):
    """edges: (src, dst, wgh, edge_idx) -> sorted candidate tuples."""
    sorted_edges:list[tuple[int, int, int, int, int, int]] = []

    for src, dst, wgh, edge_idx in edges:

        # Normalize endpoints for lexicographic ordering.
        if src < dst: a, b = src, dst
        else: a, b = dst, src

        # (weight, smaller_endpoint, larger_endpoint, edge_idx, source, destination)
        sorted_edges.append((wgh, a, b, edge_idx, src, dst))

    sorted_edges.sort()
    return sorted_edges


def kruskal_mst(
    v_count:int,
    edges:list[tuple[int, int, int, int]]
):
    _, union = make_dsu(v_count)

    mst_edges:list[int] = []
    mst_cost = 0

    # V = 1 needs no edges.
    needed = v_count - 1

    for wgh, a, b, edge_idx, src, dst in sort_edges(edges):

        if len(mst_edges) == needed: break

        # Same component -> would form a cycle.
        if not union(src, dst): continue

        mst_edges.append(edge_idx)
        mst_cost += wgh

    if len(mst_edges) != needed: return None, []

    return mst_cost, mst_edges


def kruskal_mst_trace(
    v_count: int,
    edges: list[tuple[int, int, int, int]],
    vertex_labels=None
):
    def name(v):
        if vertex_labels is not None:
            return vertex_labels[v]
        return str(v)

    find, union = make_dsu(v_count)

    mst_edges = []
    mst_edge_details = []

    mst_cost = 0
    needed = v_count - 1

    def print_state():
        edges_str = ", ".join(
            f"{name(src)}-{name(dst)} ({wgh})"
            for src, dst, wgh, _ in mst_edge_details
        )

        print(f"  MST_edge   = {{{edges_str}}}")
        print(f"  MST_cost   = {mst_cost}")
        print(f"  components = {v_count - len(mst_edges)}")

    # Initialisation
    print("\nINITIALISATION:")
    sorted_edges = sort_edges(edges)

    for wgh, a, b, edge_idx, src, dst in sorted_edges:
        print(
            f"    SORTED: "
            f"{name(src)}-{name(dst)} "
            f"(weight={wgh}, idx={edge_idx})"
        )

    print_state()

    iteration = 0

    for wgh, a, b, edge_idx, src, dst in sorted_edges:

        if len(mst_edges) == needed: break

        print(
            f"\nCONSIDER EDGE: "
            f"{name(src)}-{name(dst)} "
            f"(weight={wgh}, idx={edge_idx})"
        )

        # Reject edges whose endpoints already share a component.
        if not union(src, dst):
            print("  REJECTED: Would form a cycle (same component).")
            continue

        mst_edges.append(edge_idx)
        mst_edge_details.append((src, dst, wgh, edge_idx))

        mst_cost += wgh
        iteration += 1

        print("  SELECTED!")
        print(f"\nITERATION #{iteration}:")
        print_state()

    # Check graph connectivity.
    if len(mst_edges) != needed:
        print("\nDONE: No spanning tree exists (disconnected graph).")
        return None, []

    print("\nDONE! Minimum Spanning Tree constructed.")
    print_state()

    return mst_cost, mst_edges


def int_based_v_e():
    """src dst of vertices and edges are integers"""
    input = sys.stdin.readline

    v_count, e_count = map(int, input().split())

    # (src, dst, wgh, edge_idx)
    # edge_idx because output is likely going to be a series of edge indeces
    edges:list[tuple[int, int, int, int]] = []

    for edge_idx in range(e_count):
        src, dst, wgh = map(int, input().split())
        edges.append((src, dst, wgh, edge_idx))

    mst_cost, mst_edges = kruskal_mst(v_count, edges)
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

    # (src, dst, wgh, edge_idx)
    edges:list[tuple[int, int, int, int]] = []

    for edge_idx in range(e_count):
        src, dst, wgh = input().split()
        edges.append((v_str_to_int_map[src], v_str_to_int_map[dst], int(wgh), edge_idx))

    mst_cost, mst_edges = kruskal_mst(v_count, edges)

    return mst_cost, mst_edges
