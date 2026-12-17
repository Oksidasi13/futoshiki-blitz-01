import os
import sys

# Bit v-1 of a domain mask means value v is still possible.
GT = [0xFE, 0xFC, 0xF8, 0xF0, 0xE0, 0xC0, 0x80, 0x00]  # bits above index i
LT = [0x00, 0x01, 0x03, 0x07, 0x0F, 0x1F, 0x3F, 0x7F]  # bits below index i
_cache = {}


def layout(n):
    got = _cache.get(n)
    if got is None:
        peers = []
        umask = []
        for r in range(n):
            for c in range(n):
                peers.append(tuple(
                    [r * n + k for k in range(n) if k != c] +
                    [k * n + c for k in range(n) if k != r]))
                umask.append((1 << r) | (1 << (n + c)))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        got = (peers, units, umask)
        _cache[n] = got
    return got


def propagate(dom, stack, peers, greater, lesser, umask):
    """Queue propagation: singletons leave their row/column, each
    inequality pushes the other cell's bound. Returns the mask of
    rows/columns touched, or -1 on contradiction."""
    inq = bytearray(len(dom))
    affected = 0
    for i in stack:
        inq[i] = 1
        affected |= umask[i]
    pop = stack.pop
    append = stack.append
    while stack:
        i = pop()
        inq[i] = 0
        d = dom[i]
        if not d:
            return -1
        if d & (d - 1) == 0:
            nd = ~d
            for p in peers[i]:
                dp = dom[p]
                if dp & d:
                    dp &= nd
                    dom[p] = dp
                    if not dp:
                        return -1
                    affected |= umask[p]
                    if not inq[p]:
                        inq[p] = 1
                        append(p)
        g = greater[i]
        if g:
            keep = GT[(d & -d).bit_length() - 1]
            for j in g:
                dj = dom[j]
                nj = dj & keep
                if nj != dj:
                    dom[j] = nj
                    if not nj:
                        return -1
                    affected |= umask[j]
                    if not inq[j]:
                        inq[j] = 1
                        append(j)
        l = lesser[i]
        if l:
            keep = LT[d.bit_length() - 1]
            for j in l:
                dj = dom[j]
                nj = dj & keep
                if nj != dj:
                    dom[j] = nj
                    if not nj:
                        return -1
                    affected |= umask[j]
                    if not inq[j]:
                        inq[j] = 1
                        append(j)
    return affected


def hidden_singles(dom, units, full, scan_mask):
    """Assign values that fit in only one cell of a scanned row/column.
    Returns the changed cells, or None on contradiction."""
    stack = []
    while scan_mask:
        bit = scan_mask & -scan_mask
        scan_mask ^= bit
        unit = units[bit.bit_length() - 1]
        once = 0
        twice = 0
        for cell in unit:
            d = dom[cell]
            twice |= once & d
            once |= d
        if once != full:
            return None
        hidden = once & ~twice
        while hidden:
            b = hidden & -hidden
            hidden ^= b
            for cell in unit:
                dc = dom[cell]
                if dc & b:
                    if dc != b:
                        dom[cell] = b
                        stack.append(cell)
                    break
    return stack


def search(dom, stack, scan_mask, peers, units, umask, greater, lesser, deg, full):
    while True:
        affected = propagate(dom, stack, peers, greater, lesser, umask)
        if affected < 0:
            return None
        stack = hidden_singles(dom, units, full, scan_mask | affected)
        if stack is None:
            return None
        if not stack:
            break
        scan_mask = 0
    # Branch on the cell scoring fewest values, weighted by how many
    # inequalities bind it (2 per value, -1 per inequality).
    best = -1
    best_score = 99
    for i, d in enumerate(dom):
        if d & (d - 1):
            score = d.bit_count() * 2 - deg[i]
            if score < best_score:
                best = i
                best_score = score
    if best < 0:
        return dom
    d = dom[best]
    while d:
        b = d & -d
        d ^= b
        nd = dom.copy()
        nd[best] = b
        got = search(nd, [best], 0, peers, units, umask, greater, lesser, deg, full)
        if got is not None:
            return got
    return None


def solve_all(a):
    out = []
    idx = 1
    for _ in range(a[0]):
        n = a[idx]
        k = a[idx + 1]
        idx += 2
        nn = n * n
        full = (1 << n) - 1
        dom = [full] * nn
        stack = []
        seen = bytearray(nn)
        for i in range(nn):
            v = a[idx + i]
            if v:
                dom[i] = 1 << (v - 1)
                seen[i] = 1
                stack.append(i)
        idx += nn
        greater = [[] for _ in range(nn)]
        lesser = [[] for _ in range(nn)]
        for _ in range(k):
            lo = a[idx] * n + a[idx + 1]
            hi = a[idx + 2] * n + a[idx + 3]
            idx += 4
            greater[lo].append(hi)
            lesser[hi].append(lo)
            if not seen[lo]:
                seen[lo] = 1
                stack.append(lo)
            if not seen[hi]:
                seen[hi] = 1
                stack.append(hi)
        peers, units, umask = layout(n)
        deg = [len(greater[i]) + len(lesser[i]) for i in range(nn)]
        sol = search(dom, stack, (1 << (2 * n)) - 1, peers, units, umask,
                     greater, lesser, deg, full)
        for r in range(n):
            base = r * n
            out.append(' '.join(str(sol[base + c].bit_length()) for c in range(n)))
    return '\n'.join(out) + '\n'


def main():
    indir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    try:
        for f in os.listdir(indir):
            if f.endswith('.in'):
                name = f
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write(solve_all(list(map(int, data.split()))))
        return
    with open(indir + '/' + name, 'rb') as fh:
        data = fh.read()
    text = solve_all(list(map(int, data.split())))
    os.makedirs(outdir, exist_ok=True)
    with open(outdir + '/' + name[:-3] + '.out', 'w') as fh:
        fh.write(text)


if __name__ == '__main__':
    main()
