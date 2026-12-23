"""draw.py OUT.svg : the tours that are missing from the page, drawn the way the page draws its own: grey outline, dots at the ends."""
import sys
ROWS = [
 ('9 cells: the 57th board, with its one tour', 4, 4, ['a1-c2-a3-c4-b2-d1-c3-a2-c1'], False),
 ('10 cells: a second closed tour on one of the twelve boards', 4, 4, ['d1-c3-b1-d2-b3-a1-c2-a3-c4-b2'], True),
 ('12 cells in the 3\u00d75 frame, without a2, c3, e1', 5, 3, ['a1-b3-d2-b1-a3-c2-e3-d1-b2-d3-c1-e2', 'e2-c1-d3-b2-d1-e3-c2-a1-b3-d2-b1-a3'], False),
 ('12 cells in the 3\u00d75 frame, without b1, a3, e3', 5, 3, ['e2-c1-a2-c3-d1-b2-d3-e1-c2-a1-b3-d2', 'd2-b3-a1-c2-e1-d3-b2-d1-c3-e2-c1-a2'], False)]
P = 38; o = []; y = 16
c = lambda s: (ord(s[0]) - 97, int(s[1]) - 1)
for title, w, h, tours, closed in ROWS:
    o.append(f'<text x="16" y="{y + 12}">{title}</text>'); y += 26
    for i, t in enumerate(tours):
        v = [c(s) for s in t.split('-')]; S = set(v); X = 16 + i * (w * P + 40)
        assert len(S) == len(v) and all({abs(a[0]-b[0]), abs(a[1]-b[1])} == {1, 2} for a, b in zip(v, v[1:] + v[:closed]))
        q = lambda x, r: (X + x * P, y + (h - r) * P)
        for k in range(w + 1): o.append('<path class="g" d="M%d %dV%d"/>' % (q(k, h) + (q(k, 0)[1],)))
        for k in range(h + 1): o.append('<path class="g" d="M%d %dH%d"/>' % (q(0, k) + (q(w, k)[0],)))
        d = ''
        for x, r in S:
            for n, a, b in (((x-1, r), (x, r), (x, r+1)), ((x+1, r), (x+1, r), (x+1, r+1)), ((x, r-1), (x, r), (x+1, r)), ((x, r+1), (x, r+1), (x+1, r+1))):
                if n not in S: d += 'M%d %dL%d %d' % (q(*a) + q(*b))
        o.append(f'<path class="b" d="{d}"/>')
        m = [q(x + .5, r + .5) for x, r in v]
        o.append('<path class="t" d="M' + 'L'.join(f'{a:.0f} {b:.0f}' for a, b in m) + ('Z' if closed else '') + '"/>')
        if not closed: o += [f'<circle cx="{a:.0f}" cy="{b:.0f}" r="7"/>' for a, b in (m[0], m[-1])]
    y += h * P + 24
W = 480
open(sys.argv[1], 'w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}"><title>Knight's tours missing from the page on the smallest tourable boards</title>
<style>text{{font:14px sans-serif}}.g{{stroke:#ccc;stroke-dasharray:4 3;fill:none}}.b{{stroke:#b5b5b5;stroke-width:6;stroke-linecap:square;fill:none}}.t{{stroke:#000;stroke-width:1.6;stroke-linejoin:round;fill:none}}</style>
<rect width="{W}" height="{y}" fill="#fff"/>{"".join(o)}</svg>''')
