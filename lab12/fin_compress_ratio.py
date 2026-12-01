import sys
import heapq
from collections import Counter


def solve():
    text = sys.stdin.readline().rstrip("\r\n")
    if not text:
        return

    freq = Counter(text)
    k = len(freq)

    # Edge case: 1 unique character gives fixed_length = 0 in original logic
    if k == 1:
        print("0.00000")
        return

    # Use integers only: heap stores frequencies instead of (freq, tie_breaker, Node)
    heap = list(freq.values())
    heapq.heapify(heap)

    # The sum of all merged internal node frequencies equals the total encoded bit length
    total_bits = 0
    while len(heap) > 1:
        f1 = heapq.heappop(heap)
        f2 = heapq.heappop(heap)
        merged = f1 + f2
        total_bits += merged
        heapq.heappush(heap, merged)

    n = len(text)
    ave_length = total_bits / n
    fixed_length = (k - 1).bit_length()
    compress_ratio = (fixed_length - ave_length) / fixed_length

    print(f"{compress_ratio:.5f}")

solve()