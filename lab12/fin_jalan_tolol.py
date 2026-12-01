import sys # FIN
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
    """edges: (src, dst, wgh, is_deadly) -> sorted candidate tuples."""

    sorted_edges:list[tuple[int, int, int, int, int, int]] = []

    for src, dst, wgh, is_deadly in edges:

        # Normalize endpoints for lexicographic ordering.
        if src < dst: a, b = src, dst
        else: a, b = dst, src

        # (weight, smaller_endpoint, larger_endpoint, source, destination)
        sorted_edges.append((is_deadly, wgh, a, b, src, dst))
        # is_deadly = 0 will be prioritized first
        # id_deadly = 1 will be prioritized later after 0

    sorted_edges.sort()
    return sorted_edges


def kruskal_mst(
    v_count:int,
    edges:list[tuple[int, int, int, int]]
):
    _, union = make_dsu(v_count)

    mst_edges:list[tuple[int, int]] = []
    mst_cost = 0

    # V = 1 needs no edges.
    needed = v_count - 1

    for is_deadly, wgh, a, b, src, dst in sort_edges(edges):

        if len(mst_edges) == needed: break

        # Same component -> would form a cycle.
        if not union(src, dst): continue

        mst_edges.append((a, b))
        mst_cost += wgh

    if len(mst_edges) != needed:
        print(-1)
        return

    print(mst_cost)
    mst_edges.sort()
    for a, b in mst_edges: print(a, b)



def solve():
    input = sys.stdin.readline

    v_count, e_count, p_count = map(int, input().split())

    # (src, dst, wgh, is_deadly)
    # edge_idx because output is likely going to be a series of edge indeces
    edges:list[tuple[int, int, int, int]] = []

    # first P edges are DEADLY, use only when no other is available
    for _ in range(p_count):
        src, dst, wgh = map(int, input().split())
        edges.append((src, dst, wgh, 1))

    # next E - P edges are normal edges
    for _ in range(e_count - p_count):
        src, dst, wgh = map(int, input().split())
        edges.append((src, dst, wgh, 0))

    kruskal_mst(v_count, edges)

solve()