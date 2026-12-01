import sys
from collections import Counter
def input(): return sys.stdin.readline().rstrip('\r\n')

text = input()
n = len(text)

freq_list = dict(Counter(text))
print(len(freq_list))
for char, freq in freq_list.items(): print(char, f"{freq / n:.5f}")