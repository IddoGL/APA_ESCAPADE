import sys
from heapq import heappop as POP, heappush as PUSH
"""
Which vertex has priority?              Heap tuple ordering
Which vertex starts Dijkstra?           Explicit source vertex
How are parallel edges distinguished?	Original edge_idx (stored in prev_edge)
When does a path get replaced?          Only if strictly shorter (first-found wins ties)
"""

# Larger than any real path; int keeps comparisons fast (no float mixing).
INF = 1 << 60


def dijkstra(
    v_count:int,
    adj_list:list[list[tuple[int, int, int]]],
    source:int = 1,
    target:int|None = None
):
    """
    Single source shortest paths. Weights must be non-negative.
    target: optional early exit once that vertex is finalized.
    Returns (dist, prev_vertex, prev_edge); unreachable -> dist == INF.
    """
    dist = [INF] * (v_count + 1)
    prev_vertex = [0] * (v_count + 1)   # 0 = no predecessor (vertices are 1..V)
    prev_edge = [-1] * (v_count + 1)    # edge_idx used to reach the vertex

    dist[source] = 0

    # (distance, vertex)
    PQUEUE:list[tuple[int, int]] = [(0, source)]

    while PQUEUE:

        d, src = POP(PQUEUE)

        # Stale entry: a shorter distance was already found.
        if d > dist[src]: continue

        # First time a vertex is popped its distance is final.
        if src == target: break

        for dst, wgh, edge_idx in adj_list[src]:

            new_d = d + wgh

            # Relaxation (strict < keeps the first shortest path found).
            if new_d >= dist[dst]: continue

            dist[dst] = new_d
            prev_vertex[dst] = src
            prev_edge[dst] = edge_idx

            PUSH(PQUEUE, (new_d, dst))

    return dist, prev_vertex, prev_edge


def build_path(
    prev_vertex:list[int],
    dist:list[int],
    source:int,
    destination:int
):
    """Vertex path source -> destination, or None if unreachable."""
    if dist[destination] == INF: return None

    path = [destination]
    cur = destination

    while cur != source:
        cur = prev_vertex[cur]
        path.append(cur)

    path.reverse()
    return path


def build_edge_path(
    prev_vertex:list[int],
    prev_edge:list[int],
    dist:list[int],
    source:int,
    destination:int
):
    """Edge-index path source -> destination, or None if unreachable."""
    if dist[destination] == INF: return None

    edge_path = []
    cur = destination

    while cur != source:
        edge_path.append(prev_edge[cur])
        cur = prev_vertex[cur]

    edge_path.reverse()
    return edge_path


def dijkstra_trace(
    v_count: int,
    adj_list: list[list[tuple[int, int, int]]],
    source: int = 1,
    vertex_labels=None
):
    def name(v):
        if vertex_labels is not None:
            return vertex_labels[v]
        return str(v)

    dist = [INF] * (v_count + 1)
    prev_vertex = [0] * (v_count + 1)
    prev_edge = [-1] * (v_count + 1)

    dist[source] = 0

    finalized = []

    # (distance, vertex)
    PQUEUE = [(0, source)]

    def fmt(d):
        return "inf" if d == INF else str(d)

    def print_state():
        finalized_str = ", ".join(name(v) for v in finalized)
        dist_str = ", ".join(
            f"{name(v)}={fmt(dist[v])}" for v in range(1, v_count + 1)
        )

        print(f"  FINALIZED = {{{finalized_str}}}")
        print(f"  DIST      = {{{dist_str}}}")

    # Initialisation
    print("\nINITIALISATION:")
    print(f"Source vertex: {name(source)}")
    print_state()

    iteration = 0

    while PQUEUE:

        d, src = POP(PQUEUE)

        print(f"\nCONSIDER VERTEX: {name(src)} (distance={d})")

        # Ignore stale entries whose distance is outdated.
        if d > dist[src]:
            print("  REJECTED: Stale entry (shorter distance already known).")
            continue

        finalized.append(src)
        iteration += 1

        print("  FINALIZED!")
        print(f"\nITERATION #{iteration}:")

        for dst, wgh, edge_idx in adj_list[src]:

            new_d = d + wgh

            if new_d >= dist[dst]:
                print(
                    f"    NO IMPROVE: "
                    f"{name(src)}-{name(dst)} "
                    f"(weight={wgh}, idx={edge_idx}) "
                    f"{fmt(new_d)} >= {fmt(dist[dst])}"
                )
                continue

            print(
                f"    RELAX: "
                f"{name(src)}-{name(dst)} "
                f"(weight={wgh}, idx={edge_idx}) "
                f"{fmt(dist[dst])} -> {new_d}"
            )

            dist[dst] = new_d
            prev_vertex[dst] = src
            prev_edge[dst] = edge_idx

            PUSH(PQUEUE, (new_d, dst))

        print_state()

    print("\nDONE! Shortest distances computed.")
    print_state()

    for v in range(1, v_count + 1):
        path = build_path(prev_vertex, dist, source, v)
        if path is None:
            print(f"  {name(v)}: unreachable")
        else:
            print(f"  {name(v)}: {fmt(dist[v])} via {' -> '.join(name(p) for p in path)}")

    return dist, prev_vertex, prev_edge


def int_based_v_e():
    """src dst of vertices and edges are integers"""
    input = sys.stdin.readline

    v_count, e_count = map(int, input().split())
    adj_list:list[list[tuple[int, int, int]]] = [[] for _ in range(v_count + 1)]

    # edge_idx because output may need the edges of the path
    for edge_idx in range(e_count):
        src, dst, wgh = map(int, input().split())
        if wgh < 0: raise ValueError("Dijkstra requires non-negative weights.")
        # undirected: for a directed graph, drop the second append
        adj_list[src].append((dst, wgh, edge_idx))
        adj_list[dst].append((src, wgh, edge_idx))

    dist, prev_vertex, prev_edge = dijkstra(v_count, adj_list)
    # I can print this (remember INF = unreachable, e.g. print -1)


def str_based_v_e():
    """String vertices mapped to integers for efficient processing."""

    def input(): return sys.stdin.readline().rstrip('\r\n')

    v_count, e_count = map(int, input().split())

    # Sort labels so integer IDs preserve lexicographic ordering.
    vertices_str = sorted(input().split())

    v_str_to_int_map: dict[str, int] = {v_str: idx for idx, v_str in enumerate(vertices_str, start=1)}

    # Preserve reverse mapping if vertex labels are needed later.
    v_int_to_str_map = {idx: v_str for v_str, idx in v_str_to_int_map.items()}

    # (dst, wgh, edge_idx)
    adj_list: list[list[tuple[int, int, int]]] = [[] for _ in range(v_count + 1)]

    for edge_idx in range(e_count):
        src, dst, wgh = input().split()

        src = v_str_to_int_map[src]
        dst = v_str_to_int_map[dst]
        wgh = int(wgh)

        if wgh < 0: raise ValueError("Dijkstra requires non-negative weights.")

        adj_list[src].append((dst, wgh, edge_idx))
        adj_list[dst].append((src, wgh, edge_idx))

    dist, prev_vertex, prev_edge = dijkstra(v_count, adj_list, v_str_to_int_map["H"])

    return dist, prev_vertex, prev_edge
