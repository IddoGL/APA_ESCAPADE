# def solve():
#     n, m, q = map(int, input().split())

#     nilai_mahasiswa = sorted([float(input()) for _ in range(n)], reverse = True)
#     nilai_mahasiswa.insert(0, 0)
#     range_nilai = [float(input()) for _ in range(m-1)]
#     range_abjad = [str(input()) for _ in range(m)]
#     q_list = [int(input()) for _ in range(q)]
#     d = {range_abjad[0]: 0}

#     for i in range(1, m):
#         d[range_abjad[i]] = range_nilai[i-1]
#     d_list = list(d.items())

#     def find_abjad(n):
#         for i, (k, v) in enumerate(d_list):
#             try:
#                 upper = d_list[i+1][1]
#             except IndexError:
#                 upper = 100  
#             if n < upper:
#                 return k
#         return d_list[-1][0]
#     for i in range(q):
#         print(find_abjad(nilai_mahasiswa[q_list[i]]))
        


# solve()


def solve():
    n, m, q = map(int, input().split())

    nilai_mahasiswa = sorted([float(input()) for _ in range(n)], reverse = True)
    gaps = [0] + [float(input()) for _ in range(m-1)] + [100.1]    
    range_abjad = [str(input()) for _ in range(m)]
    q_list = [int(input()) for _ in range(q)]

    for q in q_list:
        x = nilai_mahasiswa[q-1]
        for i in range(m):
            if gaps[i] <= x < gaps[i+1]:
                print(range_abjad[i])
                break


solve()