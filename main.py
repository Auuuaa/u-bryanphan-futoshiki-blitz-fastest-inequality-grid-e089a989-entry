import sys
import os

# Futoshiki Blitz solver.
# Bitmask domains (bit v-1 set <=> value v still possible) with
# constraint propagation to a fixpoint, then MRV branching:
#   * singleton elimination across rows / columns
#   * inequality bound pruning (a < b  =>  a < max(b), b > min(a)),
#     iterated, which gives arc consistency on inequality chains
#   * hidden singles in every row / column
# Domains are a flat list of small ints, so copying state for a
# branch is one cheap list copy (at most 64 entries).

_STRUCT = {}


def _structure(n):
    """Precomputed rows, columns and popcounts for size n (cached)."""
    st = _STRUCT.get(n)
    if st is None:
        rows = [[r * n + c for c in range(n)] for r in range(n)]
        cols = [[r * n + c for r in range(n)] for c in range(n)]
        units = rows + cols
        pop = [bin(i).count("1") for i in range(1 << n)]
        # lowest set bit value (1-based) for every non-zero mask
        low = [0] * (1 << n)
        for m in range(1, 1 << n):
            low[m] = (m & -m).bit_length()
        st = (units, pop, low)
        _STRUCT[n] = st
    return st


def _propagate(dom, n, units, pop, low, ineqs):
    """Prune dom in place to a fixpoint. Return False on contradiction."""
    full = (1 << n) - 1
    while True:
        changed = False

        # --- singleton elimination + hidden singles, per unit ---
        for unit in units:
            singles = 0
            for i in unit:
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    if singles & d:
                        return False
                    singles |= d
            if singles:
                for i in unit:
                    d = dom[i]
                    if d & (d - 1):
                        nd = d & ~singles
                        if nd == 0:
                            return False
                        if nd != d:
                            dom[i] = nd
                            changed = True
            # hidden singles: a value with exactly one home in the unit
            missing = full & ~singles
            while missing:
                bit = missing & -missing
                missing ^= bit
                home = -1
                count = 0
                for i in unit:
                    if dom[i] & bit:
                        home = i
                        count += 1
                        if count > 1:
                            break
                if count == 0:
                    return False
                if count == 1 and dom[home] != bit:
                    dom[home] = bit
                    changed = True
            # naked subsets: k cells sharing the identical k-candidate
            # mask own those values, so strip them from the rest of
            # the unit (pairs and triples do most of the work).
            seen = {}
            for i in unit:
                d = dom[i]
                p = pop[d]
                if 2 <= p <= 4:
                    seen[d] = seen.get(d, 0) + 1
            for mask, cnt in seen.items():
                if cnt != pop[mask]:
                    continue
                for i in unit:
                    d = dom[i]
                    if d != mask and d & mask:
                        nd = d & ~mask
                        if nd == 0:
                            return False
                        dom[i] = nd
                        changed = True

        # --- inequality bound pruning ---
        for a, b in ineqs:
            da = dom[a]
            db = dom[b]
            if da == 0 or db == 0:
                return False
            # a < b: a must stay below the largest value b can take,
            #        b must stay above the smallest value a can take.
            na = da & ((1 << (db.bit_length() - 1)) - 1)
            nb = db & ~((1 << low[da]) - 1)
            if na == 0 or nb == 0:
                return False
            if na != da:
                dom[a] = na
                changed = True
            if nb != db:
                dom[b] = nb
                changed = True

        if not changed:
            return True


def _search(dom, n, units, pop, low, ineqs):
    if not _propagate(dom, n, units, pop, low, ineqs):
        return None
    # MRV: branch on the unresolved cell with fewest candidates.
    best = -1
    best_pop = n + 1
    for i, d in enumerate(dom):
        p = pop[d]
        if 1 < p < best_pop:
            best_pop = p
            best = i
            if p == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        solved = _search(child, n, units, pop, low, ineqs)
        if solved is not None:
            return solved
    return None


def solve_one(n, grid, ineqs):
    units, pop, low = _structure(n)
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << (v - 1)
    pairs = [(r1 * n + c1, r2 * n + c2) for r1, c1, r2, c2 in ineqs]
    solved = _search(dom, n, units, pop, low, pairs)
    if solved is None:
        # Spec guarantees a unique solution; fall back to the givens
        # rather than crashing if input ever violates that.
        solved = dom
    out = []
    for r in range(n):
        row = []
        for c in range(n):
            d = solved[r * n + c]
            row.append(str(d.bit_length()) if d and not (d & (d - 1)) else "0")
        out.append(" ".join(row))
    return "\n".join(out)


def solve_text(text):
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    results = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            ineqs.append(tuple(nums[pos:pos + 4]))
            pos += 4
        results.append(solve_one(n, grid, ineqs))
    return "\n".join(results) + ("\n" if results else "")


def main():
    in_dir = "/input"
    files = []
    try:
        if os.path.isdir(in_dir):
            files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        files = []
    if files:
        try:
            os.makedirs("/output", exist_ok=True)
        except OSError:
            pass
        for name in files:
            try:
                with open(os.path.join(in_dir, name), "r") as fh:
                    text = fh.read()
            except OSError:
                continue
            result = solve_text(text)
            stem = name[:-3]
            try:
                with open(os.path.join("/output", stem + ".out"), "w") as fh:
                    fh.write(result)
            except OSError:
                sys.stdout.write(result)
    else:
        text = sys.stdin.read()
        if text.strip():
            sys.stdout.write(solve_text(text))


if __name__ == "__main__":
    main()
