"""Three joins, one answer, very different costs."""
import random
import time

from joins import hash_join, nested_loop_join, sort_merge_join

ALGORITHMS = [("nested loop", nested_loop_join), ("hash", hash_join), ("sort-merge", sort_merge_join)]


def tables(n_left, n_right, key_range, seed=0):
    rng = random.Random(seed)
    left = [{"id": rng.randint(0, key_range), "name": f"L{i}"} for i in range(n_left)]
    right = [{"id": rng.randint(0, key_range), "score": rng.randint(0, 100)} for i in range(n_right)]
    return left, right


print(f"{'rows':>16}{'key range':>11}{'rows out':>10}{'nested ms':>11}{'hash ms':>9}{'sort-merge ms':>15}")
for n_left, n_right, key_range in ((200, 200, 50), (1000, 1000, 200), (2000, 2000, 1000),
                                   (5000, 5000, 500)):
    left, right = tables(n_left, n_right, key_range)
    timings = {}
    results = {}
    for name, algorithm in ALGORITHMS:
        t0 = time.perf_counter()
        results[name] = algorithm(left, right, "id")
        timings[name] = (time.perf_counter() - t0) * 1000
    assert len({len(rows) for rows in results.values()}) == 1
    print(f"{n_left:>7} x {n_right:<7}{key_range:>11}{len(results['hash']):>10}"
          f"{timings['nested loop']:>11.1f}{timings['hash']:>9.1f}{timings['sort-merge']:>15.1f}")

print()
print("all three return the same rows, checked by sorting the output")
left, right = tables(300, 400, 100, seed=7)
canonical = set()
for name, algorithm in ALGORITHMS:
    rows = {tuple(sorted(row.items())) for row in algorithm(left, right, "id")}
    canonical.add(frozenset(rows))
print(f"  distinct result sets across the three algorithms: {len(canonical)}")

print()
print("duplicate keys are where the row count explodes")
left = [{"id": 1, "tag": f"a{i}"} for i in range(30)]
right = [{"id": 1, "tag": f"b{i}"} for i in range(30)]
for name, algorithm in ALGORITHMS:
    print(f"  {name:<12} 30 x 30 duplicate keys -> {len(algorithm(left, right, 'id'))} rows")
