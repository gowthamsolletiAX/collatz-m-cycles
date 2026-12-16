"""Pick this shard's lake targets for one wave of the sharded CI build.

Every shard of a wave sees the same downloaded .olean set, so all shards compute the
same partition independently. Cheap shared imports may be built in several shards (identical results). Anything that
does not fit (or times out) rolls over to the next wave.
usage: python3 ci/plan.py SHARD NSHARDS  -> prints targets, one per line
"""
import glob, os, re, sys

BUDGET = 3 * 3600 + 1200   # local-equivalent seconds per shard chain (runner timeout catches overruns)
CORES = 4

def cost(m):
    n = m.split('.')[-1]
    if re.match(r'MCycle\d+Walk', n): return 45
    if re.match(r'MCycle\d+Certs', n): return 60
    if re.match(r'TwoRise\d+_\d+_\d+', n): return 900
    if 'ThreeRise' in n: return 1130
    if 'TwoRise' in n: return 4500
    return 60

imp = {}
for f in glob.glob('Collatz/**/*.lean', recursive=True) + ['Collatz.lean']:
    m = f[:-5].replace('/', '.')
    imp[m] = [l.split()[1] for l in open(f)
              if l.startswith('import ') and len(l.split()) > 1 and l.split()[1].startswith('Collatz')]
# only what the headline theorems need (skips e.g. the BenchKernel benchmark)
need, todo = set(), ['Collatz', 'Collatz.Gelfond.Main']
while todo:
    x = todo.pop()
    if x in need or x not in imp: continue
    need.add(x); todo.extend(imp[x])
imp = {m: v for m, v in imp.items() if m in need}
done = {m for m in imp if os.path.exists('.lake/build/lib/lean/' + m.replace('.', '/') + '.olean')}

order, seen = [], set()
def visit(m):
    stack = [(m, False)]
    while stack:
        x, post = stack.pop()
        if post: order.append(x); continue
        if x in seen or x not in imp: continue
        seen.add(x); stack.append((x, True))
        stack.extend((d, False) for d in imp[x])
for m in sorted(imp): visit(m)

shard, n = int(sys.argv[1]), int(sys.argv[2])
# built[s][m] = estimated finish time of m in shard s (cheap shared deps may be built in
# several shards; identical .oleans, so the merge does not care)
built, load, owner = [dict() for _ in range(n)], [0] * n, {}

def trial(s, m, extra):
    """finish time of m if built in shard s; extra collects modules s would add."""
    if m in done: return 0
    if m in built[s]: return built[s][m]
    if m in extra: return extra[m]
    f = cost(m) + max([trial(s, d, extra) for d in imp[m] if d in imp] or [0])
    extra[m] = f
    return f

sys.setrecursionlimit(20000)
for m in order:
    if m in done: continue
    cands = {owner[d] for d in imp[m] if d in owner} | {min(range(n), key=lambda i: load[i])}
    best = None
    for s in sorted(cands):
        extra = {}
        f = trial(s, m, extra)
        add = sum(cost(x) for x in extra)
        if f <= BUDGET and (load[s] + add) / CORES <= BUDGET and (best is None or (f, add) < best[:2]):
            best = (f, add, s, extra)
    if best is None: continue                                # rolls over to the next wave
    f, add, s, extra = best
    built[s].update(extra); load[s] += add
    for x in extra: owner.setdefault(x, s)

# lake builds deps itself; only print the maximal targets of this shard
mine = set(built[shard])
used = {d for m in mine for d in imp[m]}
print('\n'.join(sorted(mine - used)))
print(f'shard {shard}: {len(mine)} modules, est {load[shard]/CORES/3600:.1f} h; '
      f'{len(imp) - len(done)} left overall, {len(owner)} planned this wave', file=sys.stderr)
