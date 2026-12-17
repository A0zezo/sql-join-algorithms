# sql-join-algorithms

Three in-memory equi-join algorithms over lists of dicts: nested loops, a hash join and a sort-merge
join. All three must return exactly the same rows, and the demo measures the cost of each.

## Layout

```
joins/join.py       nested_loop_join, hash_join, sort_merge_join
tests/test_join.py  7 tests: agreement, duplicate keys, empty inputs, column merging, validation
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
            rows  key range  rows out  nested ms  hash ms  sort-merge ms
    200 x 200             50       789        2.1      0.6            0.7
   1000 x 1000           200      4957       39.7      3.4            4.1
   2000 x 2000          1000      3985      147.6      3.0            4.5
   5000 x 5000           500     50109      968.4     35.9           40.5

all three return the same rows, checked by sorting the output
  distinct result sets across the three algorithms: 1

duplicate keys are where the row count explodes
  nested loop  30 x 30 duplicate keys -> 900 rows
  hash         30 x 30 duplicate keys -> 900 rows
  sort-merge   30 x 30 duplicate keys -> 900 rows
```

`python -m pytest -q`:

```
7 passed in 0.01s
```

## What the numbers say

- At 5,000 by 5,000 rows with 500 distinct keys, nested loops take 968.4 ms against 35.9 ms for the
  hash join and 40.5 ms for sort-merge, producing 50,109 rows.
- The gap widens with size as expected: 2.1 ms against 0.6 ms at 200 rows, 147.6 ms against 3.0 ms at
  2,000 rows.
- All three return an identical result set on random tables, checked by canonicalising the rows.
- Duplicate keys multiply: 30 rows on each side sharing one key produce 900 output rows from every
  algorithm, which is what an inner join means and what people forget when a join explodes.

## Limits

- Inner equi-joins on a single column. No outer, semi, anti or range joins, no multi-column keys.
- Rows are Python dicts, so the timings include dict copying; a columnar layout would be far faster.
- The hash join does not spill to disk, and the sort-merge join sorts in memory with Python's sort.
- Column name clashes are resolved by letting the right side win, silently. A real engine would
  qualify the columns.
