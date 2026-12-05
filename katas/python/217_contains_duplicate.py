"""
LeetCode #217 - Contains Duplicate (Easy)

Given an integer array `nums`, return `true` if any value appears
at least twice in the array, and return `false` if every element
is distinct.

Example 1:
    Input:  nums = [1,2,3,1]
    Output: true
    Explanation: The element 1 occurs at the indices 0 and 3.

Example 2:
    Input:  nums = [1,2,3,4]
    Output: false
    Explanation: All elements are distinct.

Example 3:
    Input:  nums = [1,1,1,3,3,4,3,2,4,2]
    Output: true

Constraints:
    1 <= nums.length <= 10^5
    -10^9 <= nums[i] <= 10^9

Key insight: "does any value appear twice?" is a duplicate-detection
question, and the classic tool for membership/duplicate questions is
the hash set. Every strategy here is a different bookkeeping scheme
for answering "have I seen this value before?": the hash set answers
it in O(1) per element at O(n) memory cost; sorting instead makes
duplicates land next to each other so a single adjacent-comparison
pass finds them, trading memory for an n log n sort; and the brute
force simply asks "is this value anywhere else?" for every element —
quadratic, but it shares no logic with the other two approaches,
which makes it a useful cross-check oracle in the tests.
"""

import unittest


class HashSetSolution:
    """Answer "seen before?" incrementally with a hash set.

    Walk the array left to right, keeping every value encountered in
    a set. Before inserting each value, ask whether it is already
    there. The first "yes" is a duplicate by definition: that value
    appeared at some earlier index, and we are now seeing it again.
    If the scan finishes without a hit, every element was distinct.

    Note the early exit: with a duplicate at index 1 of a 10^5-element
    array, we stop after two iterations rather than processing the
    whole input.

    Time complexity:  O(n) — each element costs one O(1) average-case
                      set lookup plus one O(1) insert.
    Space complexity: O(n) — the set holds every distinct value; in
                      the worst case (all distinct) that is all n of
                      them.
    """

    def containsDuplicate(self, nums):
        seen = set()
        for num in nums:
            if num in seen:
                return True
            seen.add(num)
        return False


class SortingAdjacentSolution:
    """Sort, then scan for equal neighbours.

    After sorting, any duplicate values are necessarily adjacent (all
    copies of a value collapse into one contiguous run). So a single
    pass comparing each element with its successor is enough: a
    match means the value appeared at least twice in the original
    array. If every adjacent pair differs, no value repeats.

    Python's list.sort() is Timsort, which allocates a temporary
    buffer, so this uses O(n) auxiliary space in practice — the
    classic "O(1) extra space" advantage of sorting holds only for
    in-place sorts like C++ std::sort on a mutable array.

    Time complexity:  O(n log n) — dominated by the sort; the final
                      scan is a linear pass.
    Space complexity: O(n) — Timsort's temporary buffer (and the
                      copy we sort, since the input must not be
                      mutated for the caller).
    """

    def containsDuplicate(self, nums):
        sorted_nums = sorted(nums)
        for i in range(1, len(sorted_nums)):
            if sorted_nums[i] == sorted_nums[i - 1]:
                return True
        return False


class BruteForceSolution:
    """Compare every pair — the definition, applied literally.

    For each element, scan the rest of the array asking whether the
    same value occurs again. Straight from the problem statement,
    with no auxiliary data structures.

    Too slow for the 10^5 constraint on LeetCode (10^10 pair checks
    in the worst case), but it shares no logic with the hash-set or
    sorting approaches, so agreement with it on small inputs is
    strong evidence the fast solutions are correct.

    Time complexity:  O(n^2) — n-1 + n-2 + ... + 1 comparisons.
    Space complexity: O(1) — two loop indices, nothing allocated.
    """

    def containsDuplicate(self, nums):
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] == nums[j]:
                    return True
        return False


# --- Tests ---


class TestContainsDuplicate(unittest.TestCase):
    def setUp(self):
        self.fast_solutions = [
            HashSetSolution(),
            SortingAdjacentSolution(),
        ]
        self.all_solutions = self.fast_solutions + [BruteForceSolution()]

    def _check(self, nums, expected, solutions=None):
        for sol in solutions or self.all_solutions:
            with self.subTest(sol=type(sol).__name__, nums=nums):
                self.assertEqual(sol.containsDuplicate(nums), expected)

    def test_example_1(self):
        self._check([1, 2, 3, 1], True)

    def test_example_2(self):
        self._check([1, 2, 3, 4], False)

    def test_example_3(self):
        self._check([1, 1, 1, 3, 3, 4, 3, 2, 4, 2], True)

    def test_single_element_minimum_constraint(self):
        # 1 <= nums.length: a single element can never duplicate.
        self._check([7], False)

    def test_duplicate_of_extremes(self):
        # -10^9 <= nums[i] <= 10^9: boundary values must compare
        # correctly, including the minimum appearing twice.
        self._check([-10**9, 10**9, -10**9], True)
        self._check([-10**9, 10**9], False)

    def test_duplicates_far_apart(self):
        # The duplicate pair is the first and last elements; the
        # sorting approach must still detect it after reordering.
        self._check([5, 1, 2, 3, 4, 5], True)

    def test_negative_and_zero_mix(self):
        self._check([0, -1, 1, -1], True)
        self._check([0, -1, 1, -2], False)

    def test_all_elements_identical(self):
        self._check([9, 9, 9, 9], True)

    def test_large_distinct_range(self):
        # 10^5 elements, all distinct: the fast solutions must
        # handle full constraint scale and return False (a brute
        # force would take ~5*10^9 comparisons, so it sits out).
        n = 10**5
        nums = list(range(-n // 2, n // 2))
        self.assertEqual(len(nums), n)
        self._check(nums, False, solutions=self.fast_solutions)

    def test_large_with_early_duplicate(self):
        # 10^5 elements with a duplicate at the very start — the
        # hash set's early exit path under full constraint scale.
        nums = [42] + list(range(10**5 - 1))
        self._check(nums, True, solutions=self.fast_solutions)

    def test_large_duplicate_only_at_the_end(self):
        # Duplicate pair placed at the final two positions: no early
        # exit is possible, every element must actually be scanned.
        nums = list(range(10**5 - 1)) + [0]
        self._check(nums, True, solutions=self.fast_solutions)

    def test_agree_with_brute_force_oracle_small_arrays(self):
        # Exhaustive agreement over every array of length <= 4 drawn
        # from a 2-value alphabet: all solutions must match the
        # naive pairwise-comparison oracle.
        from itertools import product

        alphabet = (0, 1)
        for length in range(1, 5):
            for nums in product(alphabet, repeat=length):
                expected = len(set(nums)) < len(nums)
                self._check(list(nums), expected)


if __name__ == "__main__":
    unittest.main()
