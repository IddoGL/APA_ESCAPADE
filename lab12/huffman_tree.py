import sys
from heapq import heappop as POP, heappush as PUSH, heapify as HEAPIFY


def sort_symbols(freq:dict):
    """Deterministic leaf order: sorted by symbol -> (symbols, freqs) lists."""
    items = freq.items()

    symbols = [ch for ch, _ in items]
    freqs = [f for _, f in items]

    return symbols, freqs


def huffman_build(
    symbols:list,
    freqs:list[int]
):
    """Returns (root, left, right). Leaves are 0..N-1, internal nodes N..2N-2."""
    n = len(symbols)

    if n == 0: raise ValueError("Frequency table must not be empty.")

    for f in freqs:
        if f <= 0: raise ValueError("Every frequency must be greater than 0.")

    left = [-1] * (2 * n - 1)
    right = [-1] * (2 * n - 1)

    # (freq, node_id)
    PQUEUE:list[tuple[int, int]] = [(f, i) for i, f in enumerate(freqs)]
    HEAPIFY(PQUEUE)

    node = n

    while len(PQUEUE) > 1:

        f_l, l_node = POP(PQUEUE)
        f_r, r_node = POP(PQUEUE)

        # First popped = LeftChild = bit 0, second = RightChild = bit 1.
        left[node] = l_node
        right[node] = r_node

        PUSH(PQUEUE, (f_l + f_r, node))
        node += 1

    # Last node created is the root (for N = 1 the single leaf is the root).
    return node - 1 if n > 1 else 0, left, right


def huffman_cost(freqs:list[int]):
    """
    Total encoded bits (sum of freq * codeword length) without building the tree:
    equals the sum of all merge weights. Single symbol -> 0 here, but its
    codeword "0" would cost freq bits (see huffman_codes).
    """
    PQUEUE = list(freqs)
    HEAPIFY(PQUEUE)

    cost = 0

    while len(PQUEUE) > 1:
        merged = POP(PQUEUE) + POP(PQUEUE)
        cost += merged
        PUSH(PQUEUE, merged)

    return cost


def huffman_codes(
    symbols:list,
    root:int,
    left:list[int],
    right:list[int]
):
    """symbol -> codeword. Iterative DFS (no recursion limit on skewed trees)."""
    n = len(symbols)
    codes = {}

    # (node, codeword so far)
    stack = [(root, "")]

    while stack:

        node, code = stack.pop()

        # Leaf: codeword complete. Single symbol gets "0" so it is never empty.
        if node < n:
            codes[symbols[node]] = code or "0"
            continue

        # Push right first so left is processed first (output order only).
        stack.append((right[node], code + "1"))
        stack.append((left[node], code + "0"))

    return codes


def solve():
    def input(): return sys.stdin.readline().rstrip('\r\n')

    symbol_count = int(input())

    freq:dict[str, int] = {}

    for _ in range(symbol_count):
        txt = input()
        freq[txt[0]] = float(txt[2:]) # txt[1] is separator

    symbols, freqs = sort_symbols(freq)
    root, left, right = huffman_build(symbols, freqs)
    codes = huffman_codes(symbols, root, left, right)

    """ OUTPUT SPEC
    1. Outputkan symbol_count baris berisi karakter c dan hasil encoding dari karakter tersebut menurut Huffman tree.
    2. Jika terdapat banyak kemungkinan encoding yang optimal, outputkan solusi dengan nilai encoding yang lebih panjang untuk karakter yang muncul lebih awal secara leksikografis.
    3. Baris diurutkan berdasarkan urutan kemunculan di tabel frekuensi.
    """

    for char, code in codes.items():
        print(char, code)

solve()

"""SAMPLE INPUT
30
Y 0.00503
a 0.19095
n 0.05528
g 0.02513
  0.14573
f 0.01005
d 0.04020
l 0.01508
h 0.01508
w 0.01005
k 0.04020
t 0.06030
u 0.06030
. 0.02010
K 0.01005
i 0.06533
b 0.02010
: 0.00503
; 0.03015
m 0.03015
e 0.03518
, 0.01508
r 0.01508
y 0.01508
s 0.01508
p 0.03015
��� 0.00503
T 0.00503
? 0.00503
��� 0.00503
"""

"""SAMPLE OUTPUT
Y 11111001
a 00
n 0100
g 111111
  110
f 1110001
d 10111
l 100010
h 100101
w 1111010
k 11101
t 0110
u 0111
. 111001
K 1110000
i 1010
b 111100
: 11110110
; 01010
m 01011
e 10110
, 100100
r 100011
y 100111
s 100110
p 10000
��� 11111010
T 11111000
? 11110111
��� 11111011
"""