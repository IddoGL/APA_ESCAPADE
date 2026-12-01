import heapq
from heapq import heappop as POP, heappush as PUSH


def prim(graph, n, start_node):
    if start_node not in graph:
        return -1, -1
        
    visited = set()
    depths = {start_node: 0}
    MST_cost = 0
    min_heap = [(0, 0, start_node)]

    while min_heap and len(visited) < n:
        weight, depth, current = POP(min_heap)
        if current in visited:
            continue

        visited.add(current)
        MST_cost += weight
        depths[current] = depth

        for neighbor, edge_weight in graph[current]:
            if neighbor not in visited:
                PUSH(min_heap, (edge_weight, depth + 1, neighbor))

    if len(visited) != n: return -1, -1

    MST_ECC = max(depths.values())
    return MST_cost, MST_ECC


def solve():
    line = input().split()
    n, m, r = map(int, line)

    adj = {}
    for _ in range(m):
        u, v, w = map(int, input().split())
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))

    MST_cost, MST_ECC = prim(adj,n,  r)

    if MST_cost == -1:
        print(-1)
        return
    
    print(f"{int(MST_cost)} {MST_ECC}")

solve()