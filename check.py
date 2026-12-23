"""check.py FILES : every line of the lists is a proper tour on a joined board, in its frame, closed where it should be, and no two are the same tour."""
import sys
from walks import joined, openform, closedform, symmetric
from concurrent.futures import ProcessPoolExecutor
def look(name):
    closed = name.split('/')[-1].startswith('closed'); seen = set(); n = int(name.rsplit('-', 1)[1][:-4]); sym = 0
    for i, l in enumerate(open(name), 1):
        frame, holes, kind, t = l.split(); v = [(ord(c[0]) - 97, int(c[1:]) - 1) for c in t.split('-')]
        ok = len(v) == len(set(v)) == n and joined(v)
        ok &= all({abs(a[0]-b[0]), abs(a[1]-b[1])} == {1, 2} for a, b in zip(v, v[1:] + v[:closed]))
        ok &= (max(y for _, y in v) + 1, max(x for x, _ in v) + 1) == tuple(map(int, frame.split('x')))
        ok &= symmetric(v) == (kind != 'asymmetric') if not closed else True
        f = closedform(v) if closed else openform(v)
        if not ok or f in seen: return f'{name}: line {i} is WRONG'
        seen.add(f); sym += kind != 'asymmetric'
    return f'{name}: {len(seen)} tours, all different and all right; {sym} symmetric'
if __name__ == '__main__':
    with ProcessPoolExecutor(8) as p:
        for r in p.map(look, sys.argv[1:]): print(r)
