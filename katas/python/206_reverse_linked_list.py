"""
LeetCode #206 - Reverse Linked List (Easy)

Given the head of a singly linked list, reverse the list, and return
the reversed list.

Example 1:
    Input:  head = [1,2,3,4,5]
    Output: [5,4,3,2,1]

Example 2:
    Input:  head = [1,2]
    Output: [2,1]

Example 3:
    Input:  head = []
    Output: []

Constraints:
    The number of nodes in the list is in the range [0, 5000].
    -5000 <= Node.val <= 5000

Follow up: A linked list can be reversed either iteratively or
recursively. Could you implement both?

Key insight: reversing a singly linked list means flipping the
direction of every `next` pointer. The only danger is losing the rest
of the list when you redirect a node's next pointer, so every approach
is a bookkeeping scheme for "hold the remainder while you flip one
arrow". The iterative solution carries the remainder in one temporary
variable; the recursive solution lets the call stack hold it (the
untouched tail) while the reversal is applied bottom-up after the
recursion bottoms out at the last node, which becomes the new head.
"""

import sys
import unittest


class ListNode:
    """Singly linked list node, as defined on LeetCode."""

    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def build_list(values):
    """Helper: build a linked list from a Python list, return head."""
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def to_pylist(head):
    """Helper: convert a linked list back to a Python list."""
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


class IterativeThreePointerSolution:
    """Walk the list once, flipping each next pointer in place.

    Keep three references while scanning:
      * prev  — head of the already-reversed prefix (starts as None,
                because the original head must end as the last node,
                pointing at nothing);
      * curr  — the node whose outgoing arrow is being flipped now;
      * nxt   — saved reference to the rest of the list, so flipping
                curr.next does not orphan it.

    Each loop iteration performs exactly one pointer reversal:
    curr.next = prev. Then everything slides one node forward
    (prev = curr, curr = nxt). When curr falls off the end (None),
    prev is sitting on the last node of the original list — the head
    of the reversed list.

    Handles the empty list for free: the loop body never runs and the
    initial prev (None) is returned, which is the reverse of [].

    Time complexity:  O(n) — one pass over the nodes.
    Space complexity: O(1) — three references, no allocation; the
                      nodes themselves are re-linked, not copied.
    """

    def reverseList(self, head):
        prev = None
        curr = head
        while curr:
            nxt = curr.next   # save the remainder first
            curr.next = prev  # flip the arrow
            prev = curr       # reversed prefix grew by one
            curr = nxt        # advance into the saved remainder
        return prev


class RecursiveSolution:
    """Reverse everything after head, then splice head onto the end.

    Base case: a list of zero or one nodes is its own reverse, so
    return head unchanged. Otherwise, recursively reverse the sublist
    starting at head.next; that call returns new_head — the final node
    of the original list — and, crucially, the node *after* head
    (head.next) is now the *tail* of the reversed sublist. Appending
    head is therefore two statements:

        head.next.next = head   # tail of reversed rest points back at head
        head.next = None        # head is the new last node, terminate it

    The old head.next pointer is overwritten only after it has been
    used to place head, so nothing is lost even though we never keep
    an explicit temp: the recursion stack itself remembers where the
    remainder begins.

    Time complexity:  O(n) — one call per node, constant work each.
    Space complexity: O(n) — recursion stack, one frame per node. The
                      5000-node constraint comfortably fits any default
                      stack, but this is the price of the recursive
                      formulation (the iterative version avoids it).
    """

    def reverseList(self, head):
        if not head or not head.next:
            return head
        new_head = self.reverseList(head.next)
        head.next.next = head  # the node after head is the reversed tail
        head.next = None       # cut head loose as the new last node
        return new_head


class IterativeStackRebuildSolution:
    """Collect values, then rebuild the list in reverse order.

    The "library" approach: drain the list into a Python list, then
    walk that list backwards re-linking nodes (or, as here, relink the
    original nodes by pushing each onto a stack and popping). It uses
    the same node objects, so it is still an in-place relink, but the
    reversal order is driven by LIFO instead of pointer surgery.

    Useful as a cross-check oracle: it shares no logic with the other
    two solutions, so agreement between them in the tests is strong
    evidence of correctness.

    Time complexity:  O(n) — push every node, pop every node.
    Space complexity: O(n) — the stack holds all n nodes at peak.
    """

    def reverseList(self, head):
        stack = []
        node = head
        while node:
            stack.append(node)
            node = node.next
        new_head = stack[-1] if stack else None
        while stack:
            node = stack.pop()
            node.next = stack[-1] if stack else None
        return new_head


# --- Tests ---


class TestReverseLinkedList(unittest.TestCase):
    def setUp(self):
        self.solutions = [
            IterativeThreePointerSolution(),
            RecursiveSolution(),
            IterativeStackRebuildSolution(),
        ]

    def _check(self, values, expected):
        for sol in self.solutions:
            with self.subTest(sol=type(sol).__name__, values=values):
                self.assertEqual(
                    to_pylist(sol.reverseList(build_list(values))), expected
                )

    def test_example_1(self):
        self._check([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])

    def test_example_2(self):
        self._check([1, 2], [2, 1])

    def test_example_3_empty_list(self):
        # Constraint minimum: zero nodes. Must return None, not crash.
        for sol in self.solutions:
            with self.subTest(sol=type(sol).__name__):
                self.assertIsNone(sol.reverseList(None))

    def test_single_node(self):
        # A one-node list is its own reverse; exercises the recursive
        # base case and the loop-once path.
        self._check([7], [7])

    def test_two_nodes_pointer_swap(self):
        # Smallest case where an actual pointer flip happens.
        self._check([1, 2], [2, 1])

    def test_negative_values(self):
        # -5000 <= Node.val <= 5000; values must survive untouched.
        self._check([-5000, 0, 5000], [5000, 0, -5000])

    def test_duplicate_values(self):
        # Reversal is about nodes, not values — duplicates must keep
        # their positional order reversed, not be deduplicated.
        self._check([1, 1, 2, 1], [1, 2, 1, 1])

    def test_old_head_is_new_tail_terminates(self):
        # Structural check: after reversal the final node's next must
        # be None (no cycles), and the new head's next must be the old
        # tail. Guards against the classic bug of leaving the original
        # head pointing at its old neighbour (which creates a cycle
        # 5 -> 4 -> ... -> 5 in example 1).
        head = build_list([1, 2, 3])
        for sol in self.solutions:
            with self.subTest(sol=type(sol).__name__):
                rev = sol.reverseList(build_list([1, 2, 3]))
                self.assertEqual(to_pylist(rev), [3, 2, 1])
                # Walk with a step budget: a cycle would loop forever
                # or revisit node 'head'.
                seen = set()
                node = rev
                steps = 0
                while node and steps <= 5:
                    self.assertNotIn(id(node), seen)
                    seen.add(id(node))
                    node = node.next
                    steps += 1
                self.assertIsNone(node)

    def test_original_head_becomes_last_node(self):
        # Explicitly verify the identity of the nodes, not just the
        # values: the reversed list must consist of the *same* node
        # objects in reverse order — only the old tail (value 3) may
        # serve as the new head.
        for sol in self.solutions:
            with self.subTest(sol=type(sol).__name__):
                # Rebuild per solution: reversal relinks nodes, so
                # each solution needs a pristine copy.
                h = build_list([1, 2, 3])
                old_tail = h.next.next
                assert old_tail is not None
                rev = sol.reverseList(h)
                self.assertIs(rev, old_tail)  # same object: old tail is new head
                assert rev.next is not None and rev.next.next is not None
                self.assertIsNone(rev.next.next.next)  # ends cleanly

    def test_agree_with_pylist_oracle_small_lists(self):
        # Exhaustive agreement over every list of length <= 4 drawn
        # from a 3-value alphabet: all solutions must match the
        # trivial reversed(Python list) oracle.
        from itertools import product

        alphabet = (0, 1, 2)
        for length in range(5):
            for vals in product(alphabet, repeat=length):
                expected = list(vals)[::-1]
                for sol in self.solutions:
                    with self.subTest(sol=type(sol).__name__, vals=vals):
                        self.assertEqual(
                            to_pylist(sol.reverseList(build_list(vals))),
                            expected,
                        )

    def test_recursive_within_default_recursion_limit(self):
        # 900 nodes < the default recursion limit (~1000): the
        # recursive solution must work out of the box at moderate
        # scale, without touching sys settings.
        n = 900
        vals = list(range(n))
        sol = RecursiveSolution()
        self.assertEqual(
            to_pylist(sol.reverseList(build_list(vals))), vals[::-1]
        )

    def test_full_constraint_scale(self):
        # 5000 nodes at maximum constraint scale. The recursive
        # solution needs one frame per node, which exceeds Python's
        # default recursion limit (~1000), so raise it for this test.
        # Pure-Python recursion is heap-framed since CPython 3.11, so
        # a high limit does not risk a C-stack overflow here. (The
        # iterative solutions don't need this at all; LeetCode's own
        # judge raises the limit similarly for recursive submissions.)
        n = 5000
        vals = list(range(n))
        old_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(max(old_limit, n + 500))
        try:
            for sol in self.solutions:
                with self.subTest(sol=type(sol).__name__):
                    self.assertEqual(
                        to_pylist(sol.reverseList(build_list(vals))),
                        vals[::-1],
                    )
        finally:
            sys.setrecursionlimit(old_limit)


if __name__ == "__main__":
    unittest.main()
