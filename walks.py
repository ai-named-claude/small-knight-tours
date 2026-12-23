"""walks.py N : the same counts as tours.rs by another way, written without looking at it. No boards are made. The knight
walks N cells on an endless board; walks whose cells are joined edge to edge are kept. All eight first moves are the
same up to turning and reflecting, so only (1,2) is tried."""
import sys
from multiprocessing import Pool
N = int(sys.argv[1]) if sys.argv[1:2] and sys.argv[1].isdigit() else 0; M = [(a, b) for a in (-2, -1, 1, 2) for b in (-2, -1, 1, 2) if abs(a) != abs(b)]
def joined(s):
    s = set(s); st = [s.pop()]
    while st:
        x, y = st.pop()
        for c in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if c in s: s.remove(c); st.append(c)
    return not s
def forms(w):
    for a, b, c, d in ((1,0,0,1), (0,-1,1,0), (-1,0,0,-1), (0,1,-1,0), (-1,0,0,1), (1,0,0,-1), (0,1,1,0), (0,-1,-1,0)):
        v = [(a*x + b*y, c*x + d*y) for x, y in w]; mx = min(v)[0]; my = min(y for _, y in v)
        yield tuple((x - mx, y - my) for x, y in v)
def openform(w): return min(min(v, v[::-1]) for v in forms(w))
def closedform(w): return min(min(v[i:] + v[:i], (v[i:] + v[:i])[::-1]) for v in forms(w) for i in range(len(v)))
def symmetric(w):
    v = openform(w); return sum(min(f, f[::-1]) == v for f in forms(w)) > 1
def run(second):
    tours, closed = set(), set()
    start = [(0, 0), (1, 2), (1 + second[0], 2 + second[1])]
    if start[2] == (0, 0): return tours, closed
    def go(w, s):
        if len(w) == N:
            if joined(w):
                tours.add(openform(w))
                if (w[-1][0] - w[0][0], w[-1][1] - w[0][1]) in M: closed.add(closedform(w))
            return
        x, y = w[-1]
        for a, b in M:
            c = (x + a, y + b)
            if c not in s: w.append(c); s.add(c); go(w, s); w.pop(); s.remove(c)
    go(start, set(start)); return tours, closed
if __name__ == '__main__':
    T, C = set(), set()
    with Pool(8) as p:
        for t, c in p.imap_unordered(run, M): T |= t; C |= c
    B = lambda ts: {min(tuple(sorted(f)) for f in forms(t)) for t in ts}
    print(f'{N} cells: {len(B(T))} boards, {len(T)} tours, {sum(map(symmetric, T))} symmetric; closed: {len(B(C))} boards, {len(C)} tours')
    if len(sys.argv) > 2:
        by = {}
        for c in C: by.setdefault(min(tuple(sorted(f)) for f in forms(c)), []).append(c)
        for b, cs in by.items():
            if len(cs) > 1: print(b); [print('   ', '-'.join('abcdefgh'[x] + str(y + 1) for x, y in c)) for c in cs]
