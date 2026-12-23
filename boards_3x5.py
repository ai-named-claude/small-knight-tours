"""boards_3x5.py : open knight's tours of 12 cells inside the 3x5 frame, by a third method. For every way to take three cells
away it counts paths by dynamic programming over subsets, without listing a single tour, and divides by the symmetry of
the board (Burnside). Needs a second or less. The names of the cells are those of the page: a to e across, 1 to 3 up."""
from itertools import combinations
F = [(x, y) for x in range(5) for y in range(3)]
move = lambda p, q: {abs(p[0] - q[0]), abs(p[1] - q[1])} == {1, 2}
name = lambda s: ' '.join('abcde'[x] + str(y + 1) for x, y in sorted(s))
FLIPS = [lambda x, y: (x, y), lambda x, y: (4 - x, y), lambda x, y: (x, 2 - y), lambda x, y: (4 - x, 2 - y)]
def joined(s):
    s = set(s); st = [s.pop()]
    while st:
        x, y = st.pop()
        for c in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if c in s: s.remove(c); st.append(c)
    return not s
def ends(b):                                    # number of directed paths through all of b, for each start and end
    near = {p: [q for q in b if move(p, q)] for p in b}; r = {}
    for s in b:
        layer = {(frozenset([s]), s): 1}
        for _ in range(len(b) - 1):
            nxt = {}
            for (used, p), w in layer.items():
                for q in near[p]:
                    if q not in used: k = (used | {q}, q); nxt[k] = nxt.get(k, 0) + w
            layer = nxt
        for (_, p), w in layer.items(): r[s, p] = w
    return r
total = [0, 0, 0]
for cut in combinations(F, 3):
    same = [frozenset(f(*c) for c in cut) for f in FLIPS]
    if min(map(sorted, same)) != sorted(cut): continue            # one of each set of mirror images
    b = [c for c in F if c not in cut]
    if not joined(b) or {x for x, _ in b} != set(range(5)) or {y for _, y in b} != set(range(3)): continue
    e = ends(b)
    if not e: continue
    # Burnside: the mean, over the flips f that keep the board, of the number of paths that f turns into themselves.
    # Such a path is made of two halves, each the image of the other, and its middle move goes from a cell to its image.
    g = [f for f, s in zip(FLIPS, same) if s == same[0]]
    def fixed(f):                                                 # undirected paths that f turns into themselves
        if f is FLIPS[0]: return sum(e.values()) // 2
        n = 0
        def go(p, used):
            nonlocal n
            if len(used) == 6: n += move(p, f(*p)); return
            for q in b:
                if move(p, q) and q not in used and f(*q) not in used and f(*q) != q: go(q, used | {q})
        for s in b:
            if f(*s) != s: go(s, {s})
        return n // 2
    tours = sum(map(fixed, g)) // len(g)
    closing = sum(w for (p, q), w in e.items() if move(p, q)) // 2
    assert not closing or len(g) == 1
    show = next(f for f, s in zip(FLIPS, same) if (1, 0) in s or (0, 1) in s) if any((1, 0) in s or (0, 1) in s for s in same) else FLIPS[0]
    print(f'without {name(show(*c) for c in cut)}: {tours - closing:3} open tours that do not close up' + (f', and {closing} that do' if closing else ''))
    total[0] += 1; total[1] += tours - closing; total[2] += closing
print(f'{total[0]} boards, {total[1]} tours that do not close up, {total[2]} that do')
