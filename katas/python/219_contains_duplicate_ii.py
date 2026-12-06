"""
LeetCode #219 - Contains Duplicate II (Easy)

Given an integer array `nums` and an integer `k`, return `true` if there
are two distinct indices `i` and `j` in the array such that
`nums[i] == nums[j]` and `abs(i - j) <= k`.

Example 1:
    Input:  nums = [1,2,3,1], k = 3
    Output: true
    Explanation: nums[0] == nums[3] and abs(0 - 3) <= 3.

Example 2:
    Input:  nums = [1,0,1,1], k = 1
    Output: true
    Explanation: nums[2] == nums[3] and abs(2 - 3) <= 1.

Example 3:
    Input:  nums = [1,2,3,1,2,3], k = 2
    Output: false
    Explanation: The equal pairs (0,3), (1,4), (2,5) are all more
    than k = 2 apart.

Constraints:
    1 <= nums.length <= 10^5
    -10^9 <= nums[i] <= 10^9
    0 <= k <= 10^5

Key insight: this is #217 (Contains Duplicate) with a window added:
equal values only count if their indices are at most k apart. The
hash-set idea from #217 still works, but the set must only remember
the last k elements — once an element falls out of the window, it can
never again satisfy abs(i - j) <= k with anything still to come. That
"set of the last k items" pattern is the classic sliding-window hash
set. The value-to-last-index hash map keeps the same information in a
different shape: instead of evicting old values, it overwrites each
value's most recent position, so a repeat is within range exactly when
the stored index is close enough. Sorting by value (stabilised by
index) puts equal values adjacent, so any pair satisfying the window
constraint must appear among neighbouring equal runs — but the runs
must be scanned carefully, since adjacent-in-sorted-order does not
imply close-in-index-order.
"""

import unittest


class SlidingWindowSetSolution:
    """Keep a hash set of only the last k elements.

    Walk the array with index i. Before adding nums[i] to the window,
    if nums[i] is already in the set, then that stored copy sits at
    some index in [i - k, i - 1] — every element older than that was
    already evicted — so a match here is exactly the pair we want.
    Afterwards, evict nums[i - k]: it leaves the window and can never
    be within distance k of any future index.

    Edge case worth noting: when k == 0 the eviction index i - k == i,
    so the set is always empty at check time and the answer is always
    False — correct, because abs(i - j) <= 0 with distinct i, j is
    impossible. Also, k >= len(nums) degenerates to plain #217: the
    window never evicts anything.

    Time complexity:  O(n) — one pass, O(1) average set lookup/insert/
                      delete per element; the set never holds more than
                      min(k, n) entries.
    Space complexity: O(min(n, k)) — the window set.
    """

    def containsNearbyDuplicate(self, nums, k):
        window = set()
        for i, num in enumerate(nums):
            if num in window:
                return True
            window.add(num)
            if len(window) > k:
                # nums[i - k] just fell out of range; remove exactly it.
                window.remove(nums[i - k])
        return False


class LastIndexMapSolution:
    """Map each value to its most recent index.

    For every element, look up when we last saw this value. If the
    stored index j exists and i - j <= k, we are done: the closest
    possible earlier occurrence is the best candidate, so if it fails
    the window test, every older occurrence of that value fails too
    (their indices are only further away). Otherwise overwrite the
    stored index with i and continue.

    This variant never evicts — it just keeps the freshest index per
    value — which makes it immune to subtle eviction bookkeeping bugs,
    at the cost of holding one entry per distinct value.

    Time complexity:  O(n) — single pass, O(1) average dict operations.
    Space complexity: O(n) — up to one entry per distinct value
                      (O(min(n, distinct values)), worst case n).
    """

    def containsNearbyDuplicate(self, nums, k):
        last_seen = {}
        for i, num in enumerate(nums):
            j = last_seen.get(num)
            if j is not None and i - j <= k:
                return True
            last_seen[num] = i
        return False


class SortedPairScanSolution:
    """Sort value-index pairs, then check only neighbours in equal runs.

    Sort (value, index) pairs. All copies of a value are now adjacent,
    and sorting the index secondarily within a value means the closest
    index pair inside each equal run is a neighbouring pair. So the
    answer is True iff some adjacent pair (v, i), (v, j) satisfies
    j - i <= k. Any pair that is k-close must end up adjacent in this
    ordering, because every value between them in sorted order would
    have to equal v and lie between their indices — and then it would
    itself be a closer matching pair.

    Time complexity:  O(n log n) — the sort dominates; the scan is
                      linear.
    Space complexity: O(n) — the decorated pair list.
    """

    def containsNearbyDuplicate(self, nums, k):
        pairs = sorted((num, i) for i, num in enumerate(nums))
        for a, b in zip(pairs, pairs[1:]):
            if a[0] == b[0] and b[1] - a[1] <= k:
                return True
        return False


class BruteForceSolution:
    """Check every pair with abs(i - j) <= k — the statement, verbatim.

    For each index i, compare nums[i] only against the k elements
    immediately before it. Correct by definition; too slow for the
    10^5 constraint on LeetCode (up to ~10^10 comparisons), but it
    shares no logic with the window/map/sort approaches, so it makes
    a strong cross-check oracle on small inputs.

    Time complexity:  O(n * min(n, k)) — each element compares against
                      at most k predecessors.
    Space complexity: O(1).
    """

    def containsNearbyDuplicate(self, nums, k):
        n = len(nums)
        for i in range(n):
            for j in range(max(0, i - k), i):
                if nums[i] == nums[j]:
                    return True
        return False


# --- Tests ---


class TestContainsNearbyDuplicate(unittest.TestCase):
    def setUp(self):
        self.fast_solutions = [
            SlidingWindowSetSolution(),
            LastIndexMapSolution(),
            SortedPairScanSolution(),
        ]
        self.all_solutions = self.fast_solutions + [BruteForceSolution()]

    def _check(self, nums, k, expected, solutions=None):
        for sol in solutions or self.all_solutions:
            with self.subTest(sol=type(sol).__name__, nums=nums, k=k):
                self.assertEqual(sol.containsNearbyDuplicate(nums, k), expected)

    def test_example_1(self):
        self._check([1, 2, 3, 1], 3, True)

    def test_example_2(self):
        self._check([1, 0, 1, 1], 1, True)

    def test_example_3(self):
        self._check([1, 2, 3, 1, 2, 3], 2, False)

    def test_example_3_with_bigger_window_becomes_true(self):
        # Same input as example 3 but k = 5: now pairs like (0, 3)
        # fit inside the window.
        self._check([1, 2, 3, 1, 2, 3], 5, True)

    def test_k_zero_never_true(self):
        # 0 <= k: with k = 0, abs(i - j) <= 0 forces i == j, but the
        # indices must be distinct — so duplicates never qualify.
        self._check([1, 1, 1, 1], 0, False)
        self._check([1], 0, False)

    def test_single_element_minimum_constraint(self):
        # 1 <= nums.length: one element can never form a distinct pair.
        self._check([7], 3, False)

    def test_k_at_least_length_behaves_like_plain_contains_duplicate(self):
        # k >= len(nums) - 1: the window covers the whole array, so the
        # answer reduces to #217's "any duplicate at all".
        self._check([1, 2, 3, 1], 100, True)
        self._check([1, 2, 3, 4], 100, False)

    def test_boundary_value_duplicates(self):
        # -10^9 <= nums[i] <= 10^9: extremes must compare correctly.
        self._check([-10**9, 10**9, -10**9], 2, True)
        self._check([-10**9, 10**9, -10**9], 1, False)

    def test_duplicate_exactly_at_window_edge(self):
        # abs(i - j) == k is allowed (<=): the pair sits exactly on the
        # window boundary, which is where eviction off-by-one bugs show.
        self._check([1, 2, 3, 4, 1], 4, True)
        self._check([1, 2, 3, 4, 1], 3, False)

    def test_closest_occurrence_in_range_but_older_one_not(self):
        # For value 5: occurrences at indices 0 and 4 (too far for k=3),
        # then index 6 — the pair (4, 6) qualifies even though (0, 6)
        # does not. The last-index map must compare against index 4.
        self._check([5, 1, 2, 3, 5, 6, 5], 3, True)
        self._check([5, 1, 2, 3, 5, 6, 5], 1, False)

    def test_interleaved_values_each_with_own_window(self):
        # Two independent values, both cycling: neither stays within
        # k = 1 of its previous occurrence.
        self._check([1, 2, 1, 2], 1, False)
        self._check([1, 2, 1, 2], 2, True)

    def test_all_elements_identical_various_windows(self):
        self._check([9, 9, 9, 9], 1, True)
        self._check([9, 9, 9, 9], 3, True)

    def test_large_adjacent_duplicate_full_scale(self):
        # 10^5 elements, duplicate only at the final two positions with
        # k = 1: every solution must scan the whole array.
        n = 10**5
        nums = list(range(n - 1)) + [n - 2]
        self.assertEqual(len(nums), n)
        self._check(nums, 1, True, solutions=self.fast_solutions)

    def test_large_no_duplicate_full_scale(self):
        # 10^5 distinct elements: False, and no shortcut can fire early.
        n = 10**5
        nums = list(range(-n // 2, n // 2))
        self.assertEqual(len(nums), n)
        self._check(nums, n - 1, False, solutions=self.fast_solutions)

    def test_large_duplicate_far_apart_small_window_full_scale(self):
        # Duplicate pair at distance 10^5 - 1 with k = 1: both the
        # window set (evicting every step) and the map (overwriting
        # every step) must correctly return False after a full scan.
        n = 10**5
        nums = [42] + list(range(1, n))
        self._check(nums, 1, False, solutions=self.fast_solutions)

    def test_agree_with_brute_force_oracle_small_arrays(self):
        # Exhaustive agreement over arrays of length <= 4 drawn from a
        # 2-value alphabet, for every k in 0..4: all solutions must
        # match the naive windowed pairwise-comparison oracle.
        from itertools import product

        alphabet = (0, 1)
        for length in range(1, 5):
            for nums in product(alphabet, repeat=length):
                for k in range(5):
                    expected = BruteForceSolution().containsNearbyDuplicate(
                        list(nums), k
                    )
                    self._check(list(nums), k, expected)


if __name__ == "__main__":
    unittest.main()
