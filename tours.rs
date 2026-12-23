//! All knight's tours on all boards of N cells. A board is a set of cells joined edge to edge (holes allowed).
//! Tours count once under turning, reflecting and reversing. usage: tours N [list]
//! Prints for each frame: boards, tours, how many boards have k tours; then totals by symmetry.
//! With "list": every tour on a line of its own: O (open) or C (closed), frame, number of holes, symmetry, cells in order.
//! Compile with: rustc --edition 2024 -O tours.rs
use std::collections::{BTreeMap, HashSet};

type Cell = (i8, i8);
const SYM: [fn(Cell) -> Cell; 8] = [|(x, y)| (x, y), |(x, y)| (-y, x), |(x, y)| (-x, -y), |(x, y)| (y, -x),
    |(x, y)| (-x, y), |(x, y)| (x, -y), |(x, y)| (y, x), |(x, y)| (-y, -x)];
const KNIGHT: [Cell; 8] = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)];

fn normal(mut v: Vec<Cell>) -> Vec<Cell> {
    let (mx, my) = v.iter().fold((99, 99), |m, c| (m.0.min(c.0), m.1.min(c.1)));
    for c in &mut v { c.0 -= mx; c.1 -= my; }
    v
}
fn canon(v: &[Cell]) -> Vec<Cell> {
    SYM.iter().map(|g| { let mut w = normal(v.iter().map(|&c| g(c)).collect()); w.sort_unstable(); w }).min().unwrap()
}
fn boards(n: usize) -> Vec<Vec<Cell>> {
    let mut now: HashSet<Vec<Cell>> = HashSet::from([vec![(0, 0)]]);
    for _ in 1..n {
        let mut next = HashSet::new();
        for b in &now { for &(x, y) in b { for c in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)] {
            if !b.contains(&c) { let mut w = b.clone(); w.push(c); next.insert(canon(&w)); }
        } } }
        now = next;
    }
    let mut v: Vec<_> = now.into_iter().collect(); v.sort_unstable(); v
}

/// Every undirected Hamiltonian path of the knight graph, as lists of cell numbers (one direction each).
fn paths(b: &[Cell]) -> Vec<Vec<u8>> {
    let n = b.len();
    let white = b.iter().filter(|c| (c.0 + c.1) & 1 == 0).count();
    if (2 * white).abs_diff(n) > 1 { return vec![]; }
    let adj: Vec<u32> = b.iter().map(|&(x, y)| KNIGHT.iter().filter_map(|k| b.iter().position(|&c| c == (x + k.0, y + k.1))).fold(0, |m, i| m | 1 << i)).collect();
    if adj.iter().any(|&a| a == 0) || adj.iter().filter(|a| a.count_ones() == 1).count() > 2 { return vec![]; }
    fn go(at: usize, left: u32, adj: &[u32], p: &mut Vec<u8>, out: &mut Vec<Vec<u8>>) {
        if left == 0 { if p[0] < p[p.len() - 1] { out.push(p.clone()); } return; }
        // the cells left must hang together with where I stand
        let mut reach = adj[at] & left; let mut old = 0;
        while reach != old { let new = reach & !old; old = reach; let mut m = new; while m != 0 { let i = m.trailing_zeros() as usize; m &= m - 1; reach |= adj[i] & left; } }
        if reach != left { return; }
        let mut m = adj[at] & left;
        while m != 0 { let i = m.trailing_zeros() as usize; m &= m - 1; p.push(i as u8); go(i, left & !(1 << i), adj, p, out); p.pop(); }
    }
    let mut out = vec![];
    for s in 0..n { let mut p = vec![s as u8]; go(s, ((1u32 << n) - 1) & !(1 << s), &adj, &mut p, &mut out); }
    out
}
/// The tour as a drawing: its moves, sorted; the smallest of the eight positions. With it, which g leave it alone.
fn drawing(t: &[Cell], closed: bool) -> (Vec<(Cell, Cell)>, u8) {
    let form = |g: &fn(Cell) -> Cell| {
        let v = normal(t.iter().map(|&c| g(c)).collect());
        let mut e: Vec<(Cell, Cell)> = (1..v.len()).map(|i| (v[i - 1].min(v[i]), v[i - 1].max(v[i]))).collect();
        if closed { let l = v.len() - 1; e.push((v[0].min(v[l]), v[0].max(v[l]))); }
        e.sort_unstable(); e
    };
    let all: Vec<_> = SYM.iter().map(form).collect();
    let same = (0..8).filter(|&i| all[i] == all[0]).fold(0, |m, i| m | 1 << i);
    (all.into_iter().min().unwrap(), same)
}
fn holes(b: &[Cell]) -> usize {
    let (w, h) = b.iter().fold((0, 0), |m, c| (m.0.max(c.0), m.1.max(c.1)));
    let mut free: HashSet<Cell> = (-1..=w + 1).flat_map(|x| (-1..=h + 1).map(move |y| (x, y))).filter(|c| !b.contains(c)).collect();
    let mut k = 0;
    while let Some(&s) = free.iter().next() { k += 1; let mut st = vec![s]; free.remove(&s);
        while let Some((x, y)) = st.pop() { for c in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)] { if free.remove(&c) { st.push(c); } } } }
    k - 1
}
fn kind(same: u8) -> &'static str {
    match same { 1 => "asymmetric", s if s == 1 | 4 => "rotary", s if s & !(1 | 1 << 4) == 0 || s & !(1 | 1 << 5) == 0 => "axial, lateral",
        s if s & !(1 | 1 << 6) == 0 || s & !(1 | 1 << 7) == 0 => "axial, diagonal", s if s == 1 | 2 | 4 | 8 => "birotary", 255 => "octonary", _ => "biaxial" }
}

fn show(what: char, f: (i8, i8), b: &[Cell], same: u8, t: &[Cell]) {
    let wide = b.iter().map(|c| c.0).max() >= b.iter().map(|c| c.1).max(); // the longer side goes across
    let t: Vec<String> = t.iter().map(|c| if wide { *c } else { (c.1, c.0) }).map(|c| format!("{}{}", (b'a' + c.0 as u8) as char, c.1 + 1)).collect();
    println!("{what} {}x{} holes={} {} {}", f.0, f.1, holes(b), kind(same).replace(", ", "-").replace(' ', "-"), t.join("-"));
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[1].parse().unwrap();
    let list = a.get(2).is_some();
    let all = boards(n);
    // frame -> (tours on a board, holed) -> boards ; symmetry -> tours ; closed: symmetry -> tours
    let mut frames: BTreeMap<(i8, i8), BTreeMap<(usize, bool), usize>> = BTreeMap::new();
    let mut frame_sym: BTreeMap<((i8, i8), &str), usize> = BTreeMap::new();
    let (mut open, mut shut) = (BTreeMap::<&str, usize>::new(), BTreeMap::<&str, usize>::new());
    let mut shut_frames: BTreeMap<(i8, i8), [usize; 6]> = BTreeMap::new();
    let (mut re_open, mut touched, mut shut_boards) = (0, 0, 0);
    for b in &all {
        let ps = paths(b);
        if ps.is_empty() { continue; }
        touched += 1;
        let (w, h) = b.iter().fold((0, 0), |m, c| (m.0.max(c.0 + 1), m.1.max(c.1 + 1)));
        let f = (w.min(h), w.max(h));
        let (mut seen, mut cseen, mut csym) = (HashSet::new(), HashSet::new(), 0);
        for p in &ps {
            let t: Vec<Cell> = p.iter().map(|&i| b[i as usize]).collect();
            let (d, same) = drawing(&t, false);
            let (s, e) = (t[0], t[n - 1]);
            let closes = KNIGHT.contains(&(s.0 - e.0, s.1 - e.1));
            if closes { let (c, csame) = drawing(&t, true); if cseen.insert(c) { if csame != 1 { csym += 1; } if list { show('C', f, b, csame, &t); } *shut.entry(kind(csame)).or_default() += 1; } }
            if seen.insert(d) {
                *open.entry(kind(same)).or_default() += 1; *frame_sym.entry((f, kind(same))).or_default() += 1; if closes { re_open += 1; }
                if list { show('O', f, b, same, &t); }
            }
        }
        if !cseen.is_empty() {
            shut_boards += 1;
            let e = shut_frames.entry(f).or_default(); e[0] += 1; e[1] += cseen.len();
            if holes(b) > 0 { e[2] += 1; e[3] += cseen.len(); }
            let sb = (0..8).filter(|&i| { let mut w = normal(b.iter().map(|&c| SYM[i](c)).collect()); w.sort_unstable(); w == *b }).count() > 1;
            if sb { e[4] += 1; } e[5] += csym;
        }
        *frames.entry(f).or_default().entry((seen.len(), holes(b) > 0)).or_default() += 1;
    }
    println!("{n} cells: {} boards, {touched} tourable, {} tours ({re_open} of them reentrant)", all.len(), open.values().sum::<usize>());
    for (f, m) in &frames {
        let (nb, nt) = m.iter().fold((0, 0), |s, (k, v)| (s.0 + v, s.1 + k.0 * v));
        println!("  {}x{}: {nb} boards, {nt} tours; {}; {}", f.0, f.1,
            frame_sym.iter().filter(|(k, _)| k.0 == *f).map(|(k, v)| format!("{v} {}", k.1)).collect::<Vec<_>>().join(", "),
            m.iter().map(|((t, h), v)| format!("{v}{} with {t}", if *h { " holed" } else { "" })).collect::<Vec<_>>().join(", "));
    }
    println!("  open tours by symmetry: {open:?}");
    println!("  closed tours: {} on {shut_boards} boards, by symmetry {shut:?}", shut.values().sum::<usize>());
    for (f, e) in &shut_frames { println!("    closed {}x{}: {} boards, {} tours; symmetric {}B/{}T; with hole {}B/{}T", f.0, f.1, e[0], e[1], e[4], e[5], e[2], e[3]); }
}
