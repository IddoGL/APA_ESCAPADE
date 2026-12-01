import sys
from collections import Counter
from heapq import heappop as POP, heappush as PUSH, heapify as HEAPIFY
"""
Which tree has priority?                Heap tuple ordering (freq, node_id)
Which tree is the 0 (left) child?       The first one popped (smaller priority)
How are freq ties broken?               node_id = creation order (leaves sorted by symbol)
How are nodes stored?                   Flat arrays; leaves 0..N-1, internal N..2N-2
Single distinct symbol?                 Codeword "0"
"""

# Node layout:
#   node < N        -> leaf, symbols[node] is its character
#   node >= N       -> internal, children are left[node] / right[node]
# Because node_id doubles as the tie-break, the tuple (freq, node_id) is always
# unique, so the heap never has to compare anything else.


def count_frequencies(text:str, extra:dict|None = None):
    """Frequency table from text, plus optional extra counts from other sources."""
    freq = dict(Counter(text))

    if extra:
        for ch, add in extra.items():
            if add <= 0: raise ValueError("Extra frequency must be greater than 0.")
            freq[ch] = freq.get(ch, 0) + add

    return freq


def sort_symbols(freq:dict):
    """Deterministic leaf order: sorted by symbol -> (symbols, freqs) lists."""
    items = sorted(freq.items(), key=lambda kv: str(kv[0]))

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


def is_prefix_free(codes:dict):
    """After sorting, a prefix always sits directly before a word it prefixes."""
    words = sorted(codes.values())

    for i in range(len(words) - 1):
        if words[i + 1].startswith(words[i]): return False

    return True


def huffman_encode(text:str, codes:dict):
    try:
        return "".join(map(codes.__getitem__, text))
    except KeyError as error:
        raise ValueError(f"Character {error.args[0]!r} is not in the frequency table.")


def huffman_decode(
    bit_string:str,
    symbols:list,
    root:int,
    left:list[int],
    right:list[int]
):
    n = len(symbols)

    # Single leaf tree: every bit must be "0", one symbol per bit.
    if n == 1:
        if bit_string.count("0") != len(bit_string):
            raise ValueError("Invalid bit for a single-symbol Huffman tree.")
        return symbols[0] * len(bit_string)

    decoded:list = []
    cur = root

    for bit in bit_string:

        if bit == "0": cur = left[cur]
        elif bit == "1": cur = right[cur]
        else: raise ValueError("Encoded data may only contain bits 0 and 1.")

        # Leaf reached: one codeword finished, restart from root.
        if cur < n:
            decoded.append(symbols[cur])
            cur = root

    # Not back at root -> bits ended in the middle of a codeword.
    if cur != root: raise ValueError("Bit string ended before a codeword was completed.")

    return "".join(decoded)


def huffman_tree_trace(
    freq: dict,
    show_decode_of: str | None = None
):
    symbols, freqs = sort_symbols(freq)
    n = len(symbols)

    if n == 0: raise ValueError("Frequency table must not be empty.")

    for f in freqs:
        if f <= 0: raise ValueError("Every frequency must be greater than 0.")

    def name(node):
        if node < n: return repr(symbols[node])
        return f"#{node}"

    left = [-1] * (2 * n - 1)
    right = [-1] * (2 * n - 1)
    weight = list(freqs) + [0] * (n - 1)

    # (freq, node_id)
    PQUEUE = [(f, i) for i, f in enumerate(freqs)]
    HEAPIFY(PQUEUE)

    def print_state():
        forest = ", ".join(f"{name(node)}({f})" for f, node in sorted(PQUEUE))
        print(f"  FOREST = {{{forest}}}")

    # Initialisation
    print("\nINITIALISATION:")
    for i in range(n):
        print(f"    ADD LEAF: {name(i)} (freq={freqs[i]}, id={i})")
    print_state()

    node = n
    iteration = 0

    while len(PQUEUE) > 1:

        f_l, l_node = POP(PQUEUE)
        f_r, r_node = POP(PQUEUE)

        print(f"\nCONSIDER TREES: {name(l_node)} (freq={f_l}) + {name(r_node)} (freq={f_r})")

        left[node] = l_node
        right[node] = r_node
        weight[node] = f_l + f_r

        PUSH(PQUEUE, (f_l + f_r, node))

        iteration += 1

        print("  MERGED!")
        print(f"\nITERATION #{iteration}:")
        print(f"  NEW NODE {name(node)} (freq={f_l + f_r}): 0 -> {name(l_node)}, 1 -> {name(r_node)}")
        print_state()

        node += 1

    root = node - 1 if n > 1 else 0

    print("\nDONE! Huffman Tree constructed.")
    print("Tree structure:")

    # (node, edge label, indent) - iterative, left printed before right
    stack = [(root, "ROOT", "")]
    while stack:
        cur, label, indent = stack.pop()

        if cur < n:
            print(f"{indent}{label} -> {name(cur)} (freq={weight[cur]})")
            continue

        print(f"{indent}{label} -> internal (freq={weight[cur]})")
        stack.append((right[cur], "1 / right", indent + "    "))
        stack.append((left[cur], "0 / left", indent + "    "))

    codes = huffman_codes(symbols, root, left, right)

    print("\nCodewords:")
    for ch in symbols:
        print(f"  {repr(ch):8} : {codes[ch]}")
    print(f"Prefix-free? {is_prefix_free(codes)}")

    return symbols, root, left, right, codes


def text_based_input():
    """One line of text -> frequency table. Spaces count as characters."""
    def input(): return sys.stdin.readline().rstrip('\r\n')

    text = input()

    symbols, freqs = sort_symbols(count_frequencies(text))
    root, left, right = huffman_build(symbols, freqs)
    codes = huffman_codes(symbols, root, left, right)

    encoded = huffman_encode(text, codes)
    # I can print this (or huffman_decode(encoded, symbols, root, left, right))
    return encoded, codes


def freq_based_input():
    """N, then N lines of 'symbol frequency'."""
    def input(): return sys.stdin.readline().rstrip('\r\n')

    n = int(input())

    freq:dict[str, int] = {}

    for _ in range(n):
        ch, f = input().split()
        freq[ch] = int(f)

    symbols, freqs = sort_symbols(freq)
    root, left, right = huffman_build(symbols, freqs)

    return huffman_codes(symbols, root, left, right)
