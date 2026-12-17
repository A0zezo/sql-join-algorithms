"""Three in-memory equi-join algorithms over lists of dicts.

Nested loops compare every pair, which is fine for tiny tables and hopeless for large ones. A hash
join builds a lookup on the smaller side, and a sort-merge join sorts both sides and walks them
once. All three must return exactly the same rows.
"""
from __future__ import annotations

from collections import defaultdict


def _check(left, right, key):
    if not isinstance(key, str):
        raise TypeError("the join key must be a column name")
    for row in left:
        if key not in row:
            raise KeyError(f"left row has no {key!r} column")
    for row in right:
        if key not in row:
            raise KeyError(f"right row has no {key!r} column")


def _merge(left_row, right_row, key):
    merged = dict(left_row)
    merged.update({name: value for name, value in right_row.items() if name != key})
    return merged


def nested_loop_join(left, right, key):
    """Compare every left row with every right row."""
    _check(left, right, key)
    out = []
    for left_row in left:
        for right_row in right:
            if left_row[key] == right_row[key]:
                out.append(_merge(left_row, right_row, key))
    return out


def hash_join(left, right, key):
    """Index the right side by key, then probe it once per left row."""
    _check(left, right, key)
    table = defaultdict(list)
    for right_row in right:
        table[right_row[key]].append(right_row)
    out = []
    for left_row in left:
        for right_row in table.get(left_row[key], ()):
            out.append(_merge(left_row, right_row, key))
    return out


def sort_merge_join(left, right, key):
    """Sort both sides on the key and walk them together."""
    _check(left, right, key)
    left_sorted = sorted(left, key=lambda row: row[key])
    right_sorted = sorted(right, key=lambda row: row[key])
    out = []
    i = j = 0
    while i < len(left_sorted) and j < len(right_sorted):
        left_key = left_sorted[i][key]
        right_key = right_sorted[j][key]
        if left_key < right_key:
            i += 1
        elif left_key > right_key:
            j += 1
        else:
            i_end = i
            while i_end < len(left_sorted) and left_sorted[i_end][key] == left_key:
                i_end += 1
            j_end = j
            while j_end < len(right_sorted) and right_sorted[j_end][key] == right_key:
                j_end += 1
            for a in range(i, i_end):
                for b in range(j, j_end):
                    out.append(_merge(left_sorted[a], right_sorted[b], key))
            i, j = i_end, j_end
    return out
