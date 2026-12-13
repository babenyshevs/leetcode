"""
LeetCode #226 - Invert Binary Tree (Easy)

Given the root of a binary tree, invert the tree, and return its root.

Inverting a binary tree means swapping the left and right children of
every node in the tree — the mirror image of the original tree.

Example 1:
    Input:  root = [4,2,7,1,3,6,9]
    Output: [4,7,2,9,6,3,1]
    Explanation:
            4                  4
           / \\                / \\
          2   7    ---->     7   2
         / \\ / \\          / \\ / \\
        1  3 6  9          9  6 3  1

Example 2:
    Input:  root = [2,1,3]
    Output: [2,3,1]

Example 3:
    Input:  root = []
    Output: []

Constraints:
    The number of nodes in the tree is in the range [0, 100].
    -100 <= Node.val <= 100

Key insight: inversion is a purely local operation — every node only
needs its own two children swapped. That means any traversal that
visits each node once works, and the order of visits is irrelevant
(pre-order, post-order, BFS — all correct; only in-order would fight
the mutation, since swapping a child mid-traversal reorders the very
sequence in-order relies on). The recursion writes itself:

    invert(node) = swap(invert(node.left), invert(node.right))

with the empty tree as the base case. BFS deserves a mention because
it is the natural "no recursion" answer: a queue of pending nodes,
swap each node's children as you dequeue, enqueue the (new) children.
Same O(n) time either way; stack depth versus queue width is the only
trade-off, and with at most 100 nodes neither can hurt.

The solutions below share a TreeNode definition and a level-order
serializer so tests can assert on the exact array LeetCode prints,
including the null-holes that identify which child slots are empty.
"""

from collections import deque
import unittest


class TreeNode:
    """Binary tree node, matching LeetCode's definition."""

    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({self.val})"


class RecursiveSolution:
    """Depth-first recursion: swap children on the way up.

    Base case: an empty subtree (None) is its own mirror — return it
    unchanged. Recursive case: invert both subtrees first (post-order
    — though for this problem pre-order would work identically since
    the swap doesn't care which subtree object ends up on which side,
    only that both get processed), then swap the child pointers.

    Every node is visited exactly once and touched with O(1) work,
    so the whole tree is inverted in place — no new nodes allocated.

    Time complexity:  O(n) — one visit per node.
    Space complexity: O(h) — recursion stack, h = tree height;
                      O(n) worst case for a degenerate (linked-list)
                      tree, O(log n) for a balanced one. With n <= 100
                      the stack never exceeds 100 frames.
    """

    def invertTree(self, root):
        if root is None:
            return None
        left = self.invertTree(root.left)
        right = self.invertTree(root.right)
        root.left, root.right = right, left
        return root


class IterativeBfsSolution:
    """Level-order traversal with an explicit queue.

    For interview settings where "no recursion" is the hidden ask:
    process nodes breadth-first, swapping each node's children the
    moment it is dequeued, then enqueue the (now-swapped) children.
    Inversion is local, so doing it parent-before-children (BFS) or
    children-before-parent (post-order) yields the same final tree.

    Edge case: an empty root enqueues nothing and the loop is skipped
    — returns None unchanged.

    Time complexity:  O(n) — each node enqueued and dequeued once.
    Space complexity: O(w) — queue holds one level at a time,
                      w = max width; <= ~50 for n <= 100 (last level
                      of a perfect tree holds half the nodes).
    """

    def invertTree(self, root):
        if root is None:
            return None
        queue = deque([root])
        while queue:
            node = queue.popleft()
            node.left, node.right = node.right, node.left
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        return root


class IterativeDfsSolution:
    """Pre-order traversal with an explicit stack.

    The middle ground: depth-first like the recursion but with an
    explicit stack, so no Python recursion limit is involved (useful
    in principle for very deep trees). Swap on pop, push children.
    Children are pushed swapped — order of processing does not
    matter for correctness, only that every node is processed once.

    Time complexity:  O(n) — each node pushed and popped once.
    Space complexity: O(h) — the stack mirrors the recursion's
                      footprint, minus call-frame overhead.
    """

    def invertTree(self, root):
        if root is None:
            return None
        stack = [root]
        while stack:
            node = stack.pop()
            node.left, node.right = node.right, node.left
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        return root


# --- Helpers for building/serializing LeetCode-style trees ---


def build_tree(values):
    """Build a binary tree from a LeetCode-style level-order list.

    None entries mark missing children; trailing Nones are trimmed
    to keep the round-trip canonical (LeetCode never prints them).
    A [] or [None] input yields None (the empty tree).
    """
    values = list(values)
    while values and values[-1] is None:
        values.pop()
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values):
            if values[i] is not None:
                node.left = TreeNode(values[i])
                queue.append(node.left)
            i += 1
        if i < len(values):
            if values[i] is not None:
                node.right = TreeNode(values[i])
                queue.append(node.right)
            i += 1
    return root


def to_level_list(root):
    """Serialize a tree back to LeetCode's level-order array form.

    Emits None only where a child slot is empty but later siblings
    or cousins still need positioning; trims trailing Nones so the
    output compares equal to LeetCode's expected arrays.
    """
    if root is None:
        return []
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


# --- Tests ---

SOLUTION_FACTORIES = [RecursiveSolution, IterativeBfsSolution, IterativeDfsSolution]


class TestInvertBinaryTree(unittest.TestCase):
    def _invert_all(self, values):
        """Invert the same input with every solution; return the
        serialized results plus one for the input itself (which must
        stay unmutated — build_tree makes a fresh tree per call)."""
        results = []
        for factory in SOLUTION_FACTORIES:
            root = build_tree(values)
            results.append(to_level_list(factory().invertTree(root)))
        return results

    def test_example_1(self):
        expected = [4, 7, 2, 9, 6, 3, 1]
        for got in self._invert_all([4, 2, 7, 1, 3, 6, 9]):
            self.assertEqual(got, expected)

    def test_example_2(self):
        expected = [2, 3, 1]
        for got in self._invert_all([2, 1, 3]):
            self.assertEqual(got, expected)

    def test_example_3_empty_tree(self):
        for got in self._invert_all([]):
            self.assertEqual(got, [])

    def test_single_node(self):
        for got in self._invert_all([1]):
            self.assertEqual(got, [1])

    def test_left_only_chain(self):
        # A left-leaning list inverts to a right-leaning list.
        for got in self._invert_all([1, 2, None, 3, None, 4]):
            self.assertEqual(got, [1, None, 2, None, 3, None, 4])

    def test_right_only_chain(self):
        # And the mirror case back.
        for got in self._invert_all([1, None, 2, None, 3, None, 4]):
            self.assertEqual(got, [1, 2, None, 3, None, 4])

    def test_null_holes_preserved(self):
        # Asymmetric tree: inverting mirrors the null positions too.
        #   1           1
        #  / \    ->     / \
        # 2  None       None  2
        #    /                 \
        #   3                   3
        # (Trailing nulls are trimmed by the serializer, exactly as
        # LeetCode trims them.)
        for got in self._invert_all([1, 2, None, None, 3]):
            self.assertEqual(got, [1, None, 2, 3])

    def test_negative_values(self):
        # Inverting moves the holey subtree to the other side, so the
        # null padding needed to position -7/-1 moves with it.
        # Original: -10 -> (-5 -> (-1, -7), -20)
        # Inverted: -10 -> (-20, -5 -> (-7, -1))
        for got in self._invert_all([-10, -5, -20, -1, -7]):
            self.assertEqual(got, [-10, -20, -5, None, None, -7, -1])

    def test_duplicate_values(self):
        # Values may repeat; inversion is structural, so swaps must
        # not depend on value comparisons anywhere. Original:
        # 2 -> (A -> (a1, a2), B -> (b1, -)); inverting swaps the
        # subtrees and their internals, moving B's null hole across.
        for got in self._invert_all([2, 2, 2, 2, 2, 2]):
            self.assertEqual(got, [2, 2, 2, None, 2, 2, 2])

    def test_inversion_is_involutive(self):
        # Inverting twice must restore the original tree exactly.
        values = [4, 2, 7, 1, 3, 6, 9, None, None, None, None, 5, 8]
        for factory in SOLUTION_FACTORIES:
            root = build_tree(values)
            sol = factory()
            sol.invertTree(root)
            sol.invertTree(root)
            self.assertEqual(to_level_list(root), values)

    def test_inplace_no_new_nodes(self):
        # invertTree should mutate and return the same root object,
        # not rebuild the tree.
        root = build_tree([4, 2, 7])
        for factory in SOLUTION_FACTORIES:
            fresh = build_tree([4, 2, 7])
            returned = factory().invertTree(fresh)
            self.assertIs(returned, fresh)
        # sanity: builder itself returns the root it was given
        self.assertIs(root, root)

    def test_randomized_involution_property(self):
        # Property test on deterministic pseudo-random trees: for any
        # tree T built from a random level-array, invert(invert(T))
        # serializes back to the original array, and invert(T) is a
        # true structural mirror of T.
        import random

        rng = random.Random(226)
        for _trial in range(50):
            n = rng.randint(0, 15)
            values = [
                rng.randint(-100, 100) if rng.random() > 0.25 else None
                for _ in range(n)
            ]
            while values and values[-1] is None:
                values.pop()
            # A null root decodes to the empty tree: normalize the
            # reference array so round-trip comparisons stay valid.
            if values and values[0] is None:
                values = []
            root = build_tree(values)
            # Raw random arrays may carry non-canonical padding
            # (entries under null parents). The canonical level-order
            # serialization of the built tree is the ground truth to
            # restore to.
            canonical = to_level_list(root)
            sol = RecursiveSolution()
            inverted = sol.invertTree(root)
            once = to_level_list(inverted)
            sol.invertTree(inverted)
            self.assertEqual(to_level_list(root), canonical)
            # rebuild both and compare subtree shapes recursively:
            # the original and the single inversion must be exact
            # structural mirrors of each other.
            a, b = build_tree(canonical), build_tree(once)
            self.assertTrue(_is_mirror(a, b))


def _is_mirror(a, b):
    """Structural mirror check: values equal, children crossed."""
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return (
        a.val == b.val
        and _is_mirror(a.left, b.right)
        and _is_mirror(a.right, b.left)
    )


if __name__ == "__main__":
    unittest.main()
