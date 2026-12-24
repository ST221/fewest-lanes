"""Fewest subsets that cover {0..U-1}, for a batch of instances: /input/<id>.in -> /output/<id>.out.

What is still uncovered is one integer, one bit an element, the rarest element in the lowest bit.
First a narrow beam finds some cover. Then the search asks for one subset less, again and again,
until the answer is no: that is the proof.

The search looks at one state through a single long integer in which every subset has a few bits
of its own (a lane) holding its overlap with the state. Six table entries add up to it. With j
subsets left a state is dropped if
  1. no subset holds a j-th of it, or
  2. the elements cost more than j, an element costing 1 / (best overlap of a subset that has it).
"""
import os


def fewest(U, M, sets):
    grid = ''.join([format(s | 1 << U, 'b') for s in sets])
    cols = [grid[i::U + 1] for i in range(1, U + 1)]
    cols.sort(key=lambda c: c.count('1'), reverse=True)
    if '1' not in cols[-1]:
        return -1
    grid = ''.join(cols)
    full = (1 << U) - 1
    rest = [full ^ int(grid[i::M], 2) for i in range(M)]    # what each subset leaves uncovered
    big = U - min(map(int.bit_count, rest))
    floor = -(-U // big)
    having = {}                                             # an element's bit -> rest of its subsets

    level = [full]
    size = 0
    while 1:
        size += 1
        after = set()
        for r in level:
            b = r & -r
            if b not in having:
                having[b] = [n for n in rest if not n & b]
            after.update([r & n for n in having[b]])
        if 0 in after:
            break
        level = sorted(after, key=int.bit_count)[:16]

    A = None
    while size > floor:
        k = j = size - 1
        wait = [[] for _ in range(k + 1)]                   # wait[j]: states with j subsets to go
        wait[k] = [full]
        hit = 0
        while j <= k:
            level = wait[j]
            if not level:
                j += 1
                continue
            wait[j] = level[:-30]                           # the 30 with the least left go first
            level = level[-30:]
            most = big * (j - 1)
            after = set()
            add = after.add
            if j > 6:
                for r in level:
                    b = r & -r
                    if b not in having:
                        having[b] = [n for n in rest if not n & b]
                    after.update([x for n in having[b] if (x := r & n).bit_count() <= most])
            else:
                if A is None:
                    # a lane is 4, 5, 6 or 8 bits wide; its top bit stays free for the comparison
                    if big < 16:
                        w = 4 if big < 8 else 5
                        gap = ''
                        base = 1 << w
                    else:
                        w = 6 if big < 32 else 8
                        gap = '0'
                        base = 8 if big < 32 else 16
                    lane = [int(gap.join(c), base) for c in cols[::-1]] + [0] * (42 - U)
                    tables = []
                    for i in 0, 7, 14, 21, 28, 35:
                        t = [0]
                        for v in lane[i:i + 7]:
                            t += [v + a for a in t]
                        tables.append(t)
                    A, B, C, D, E, F = tables
                    one = int(gap.join('1' * M), base)
                    top = 1 << w - 1
                    high = one * top
                    reach = [(top - t) * one for t in range(big + 2)]
                    of = {top << w * (M - 1 - i): n for i, n in enumerate(rest)}
                    step = [0, 0] + [1 / (t - 1) - 1 / t for t in range(2, big + 2)]
                for r in level:
                    p = r.bit_count()
                    t = (p + j - 1) // j
                    P = A[r & 127] + B[r >> 7 & 127] + C[r >> 14 & 127] + D[r >> 21 & 127] + E[r >> 28 & 127] + F[r >> 35]
                    f = h = P + reach[t] & high             # subsets with an overlap of t or more
                    if not f:
                        continue
                    if j < 2:
                        hit = 1
                        break
                    while h:
                        g = h
                        t += 1
                        h = P + reach[t] & high
                    t -= 1                                  # the largest overlap; g: who has it
                    spare = j - p / t + 1e-9
                    q = r
                    h = g
                    while 1:
                        while h:
                            b = h & -h
                            h ^= b
                            q &= of[b]
                        if not q:
                            break
                        spare -= step[t] * q.bit_count()
                        if spare < 0:
                            break
                        t -= 1
                        h = P + reach[t] & high
                        h ^= g
                        g |= h
                        if h.bit_count() > 5:
                            break
                    if spare < 0:
                        continue
                    b = r & -r
                    if b not in having:
                        having[b] = [n for n in rest if not n & b]
                    c = having[b]
                    if f.bit_count() < len(c):              # a cover needs one of the subsets in f
                        while f:
                            b = f & -f
                            f ^= b
                            x = r & of[b]
                            if x.bit_count() <= most:
                                add(x)
                    else:                                   # and one that has the lowest element
                        after.update([x for n in c if (x := r & n).bit_count() <= most])
            if hit or 0 in after:
                hit = 1
                break
            j -= 1
            if after:
                wait[j] += sorted(after, key=int.bit_count, reverse=True)
            else:
                j += 1
        if not hit:
            break
        size -= 1
    return size


def main():
    name = [f for f in os.listdir('/input') if f.endswith('.in')][0]
    with open('/input/' + name, 'rb') as f:
        lines = f.read().split(b'\n')
    bit = {b'%d' % i: 1 << i for i in range(40)}.__getitem__
    out = []
    at = 1
    for _ in range(int(lines[0])):
        U, M = map(int, lines[at].split())
        at += 1
        out.append(b'%d\n' % fewest(U, M, [sum(map(bit, s.split()[1:])) for s in lines[at:at + M]]))
        at += M
    with open('/output/' + name[:-3] + '.out', 'wb') as f:
        f.write(b''.join(out))


if __name__ == '__main__':
    main()
    os._exit(0)
