import os
import sys

BIT = [1 << i for i in range(41)]


def mcq_alpha(n, adj):
    """Size of a maximum independent set, found as a maximum clique of the
    complement graph by Tomita-style branch and bound with a greedy
    colouring bound.  adj[v] is a bitmask of v's neighbours."""
    full = (1 << n) - 1
    comp = [full & ~adj[v] & ~BIT[v] for v in range(n)]
    # Lower bound: greedy independent set taking a minimum-degree vertex.
    cand = full
    best = 0
    while cand:
        m = cand
        bv = -1
        bd = 99
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            d = (adj[v] & cand).bit_count()
            if d < bd:
                bd = d
                bv = v
        best += 1
        cand &= comp[bv]
    best = [best]

    def expand(P, depth):
        # Greedy colouring of P in the complement graph; colour classes are
        # cliques of the original graph, so each adds at most one vertex to
        # an independent set.  Vertices come out in nondecreasing colour.
        verts = []
        colors = []
        rest = P
        color = 0
        while rest:
            color += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                verts.append(v)
                colors.append(color)
                rest &= ~lsb
                avail &= ~lsb & ~comp[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + colors[i] <= best[0]:
                return
            v = verts[i]
            newP = P & comp[v]
            if newP:
                expand(newP, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            P &= ~BIT[v]

    expand(full, 0)
    return best[0]


def relabel_alpha(n, adj):
    """mcq_alpha after renumbering vertices by ascending degree, which
    sharpens the colouring bound on irregular sparse/medium graphs."""
    order = sorted(range(n), key=lambda v: adj[v].bit_count())
    pos = [0] * n
    for i, v in enumerate(order):
        pos[v] = i
    radj = [0] * n
    for i, v in enumerate(order):
        m = adj[v]
        s = 0
        while m:
            lsb = m & -m
            s |= BIT[pos[lsb.bit_length() - 1]]
            m ^= lsb
        radj[i] = s
    return mcq_alpha(n, radj)


def reduced_alpha(n, adj):
    """Leaf/isolated reductions, then solve each remaining component apart.
    An isolated vertex is in some maximum independent set; so is a leaf
    (take the leaf, drop it and its neighbour)."""
    cand = (1 << n) - 1
    taken = 0
    while cand:
        m = cand
        acted = False
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[v] & cand
            d = nb.bit_count()
            if d == 0:
                taken += 1
                cand &= ~lsb
                acted = True
            elif d == 1:
                taken += 1
                cand &= ~(lsb | nb)
                acted = True
                break
        if not acted:
            break
    alpha = taken
    rest = cand
    while rest:
        # One connected component of what is left, by frontier expansion.
        comp_mask = 0
        frontier = rest & -rest
        while frontier:
            comp_mask |= frontier
            nxt = 0
            m = frontier
            while m:
                lsb = m & -m
                nxt |= adj[lsb.bit_length() - 1]
                m ^= lsb
            frontier = nxt & rest & ~comp_mask
        rest &= ~comp_mask
        verts = []
        m = comp_mask
        while m:
            lsb = m & -m
            verts.append(lsb.bit_length() - 1)
            m ^= lsb
        k = len(verts)
        if k == 1:
            alpha += 1
            continue
        # Renumber the component by ascending degree while rebuilding it.
        verts.sort(key=lambda v: (adj[v] & comp_mask).bit_count())
        pos = {v: i for i, v in enumerate(verts)}
        sub = [0] * k
        for i, v in enumerate(verts):
            m = adj[v] & comp_mask
            s = 0
            while m:
                lsb = m & -m
                s |= BIT[pos[lsb.bit_length() - 1]]
                m ^= lsb
            sub[i] = s
        alpha += mcq_alpha(k, sub)
    return alpha


def vertex_cover_size(n, adj):
    if n == 0:
        return 0
    degs = [a.bit_count() for a in adj]
    lo = min(degs)
    hi = max(degs)
    avg = sum(degs) / n
    if lo <= 1 or (avg <= 7 and hi - lo >= 3):
        alpha = reduced_alpha(n, adj)
    elif avg <= 7 and not _connected(n, adj):
        # Sparse and split into pieces (disjoint cycles, cliques, ...):
        # solving the pieces apart beats one search over the union.
        alpha = reduced_alpha(n, adj)
    elif avg <= 13 and hi - lo >= 3:
        alpha = relabel_alpha(n, adj)
    else:
        alpha = mcq_alpha(n, adj)
    return n - alpha


def _connected(n, adj):
    seen = 1
    frontier = 1
    while frontier:
        nxt = 0
        m = frontier
        while m:
            lsb = m & -m
            nxt |= adj[lsb.bit_length() - 1]
            m ^= lsb
        frontier = nxt & ~seen
        seen |= frontier
    return seen == (1 << n) - 1


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        m = nums[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[i]
            v = nums[i + 1]
            i += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        out.append(str(vertex_cover_size(n, adj)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
        names.sort()
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "wb") as f:
            f.write(result)
        os.chmod(out_path, 0o644)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
