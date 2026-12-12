"""
LeetCode #225 - Implement Stack using Queues (Easy)

Implement a last-in-first-out (LIFO) stack using only two queues.
The implemented stack should support all the functions of a normal
stack (push, top, pop, and empty).

Implement the MyStack class:
    void push(int x)   Pushes element x to the top of the stack.
    int pop()          Removes the element on the top of the stack
                       and returns it.
    int top()          Returns the element on the top of the stack.
    boolean empty()    Returns true if the stack is empty, false
                       otherwise.

Notes: you must use only standard operations of a queue — push to
back, peek/pop from front, size, and is empty. Depending on the
language the queue may not be supported natively; you may simulate
a queue using a list or deque as long as you use only the queue's
standard operations.

Example 1:
    Input:
        ["MyStack","push","push","top","pop","empty"]
        [[],[1],[2],[],[],[]]
    Output: [null,null,null,2,2,false]
    Explanation:
        MyStack myStack = new MyStack();
        myStack.push(1);      // stack: [1]
        myStack.push(2);      // stack: [1, 2]  (2 on top)
        myStack.top();        // returns 2
        myStack.pop();        // returns 2
        myStack.empty();      // returns False

Constraints:
    1 <= x <= 9
    At most 100 calls will be made to push, pop, top, and empty.
    All the calls to pop and top are valid.

Follow-up: can you implement the stack using only one queue?

Key insight: a queue reverses nothing — it is FIFO where a stack is
LIFO — so the trick is to pay the reversal cost on whichever
operation can afford it. If pushes are rare and pops frequent, keep
push O(1) and pay O(n) on pop/top by draining all but the last
element into a spare queue. If pushes dominate, pay O(n) on push by
rotating the freshly enqueued element to the front of the queue; pop
and top then become O(1) reads of the front. The one-queue follow-up
is the same rotation trick with no spare queue: enqueue x, then move
the previous n - 1 elements from the front to the back so x ends up
at the front. In every variant the invariant is "queue front ==
stack top"; the only choice is when the elements are rearranged.

Everything here runs against a minimal Queue wrapper that exposes
exactly the four legal operations (enqueue, dequeue, front peek,
size/empty), so it is impossible to accidentally use deque's
stack-side operations — the "queues only" rule is enforced by the
type, not by discipline.
"""

from collections import deque
import unittest


class Queue:
    """A queue exposing only the operations LeetCode allows.

    Legal queue operations and their deque equivalents used here:
        enqueue(x)  -> push to back       (deque.append)
        dequeue()   -> pop from front     (deque.popleft)
        front()     -> peek at front      (deque[0])
        size()      -> size               (len)
        is_empty()  -> is empty           (size() == 0)

    Notably absent: appendleft, pop (back removal), indexing beyond
    the front, rotation, and reversal — i.e. everything that would
    make the "stack via queues" exercise trivial or illegal.
    """

    def __init__(self):
        self._items = deque()

    def enqueue(self, x):
        self._items.append(x)

    def dequeue(self):
        return self._items.popleft()

    def front(self):
        return self._items[0]

    def size(self):
        return len(self._items)

    def is_empty(self):
        return len(self._items) == 0


class PushExpensiveSolution:
    """One queue, O(n) push, O(1) pop/top — the follow-up answered.

    Invariant: the front of the queue is always the top of the stack.
    To keep that invariant on push, enqueue x at the back, then
    rotate the size() - 1 elements that were already there: dequeue
    each and immediately enqueue it back. After the rotation x sits
    at the front, and everything behind it keeps its original order.

    Edge case: pushing into an empty stack performs zero rotations
    (size() - 1 == 0), so the first push is O(1).

    Time complexity:  push O(n); pop O(1); top O(1); empty O(1).
    Space complexity: O(n) — the single queue, which is the storage
                      the problem requires anyway.
    """

    def __init__(self):
        self._q = Queue()

    def push(self, x):
        self._q.enqueue(x)
        for _ in range(self._q.size() - 1):
            self._q.enqueue(self._q.dequeue())

    def pop(self):
        return self._q.dequeue()

    def top(self):
        return self._q.front()

    def empty(self):
        return self._q.is_empty()


class PopExpensiveTwoQueuesSolution:
    """Two queues, O(1) push, O(n) pop/top — the 'cheap push' design.

    Invariant: q_main holds the stack in push order, so the *back*
    of q_main is the top of the stack. push is a plain enqueue.
    pop/top must therefore reach the last element, and the only way
    through a queue is the long way: dequeue size() - 1 elements
    from q_main into q_aux (order preserved — FIFO in, FIFO out),
    leaving exactly the top element alone in q_main.

    pop():  take that last element as the answer, then swap q_aux
            into the q_main role; the queue that held it is empty
            and becomes the new scratch queue.
    top():  same drain, record the last element, then enqueue it
            back onto q_aux before swapping — restoring the exact
            previous state, since it was the back anyway.

    Edge cases: size() - 1 == 0 on a single-element stack drains
    nothing. empty() just asks q_main. The two-queue requirement in
    the statement ('using only two queues') is satisfied exactly.

    Time complexity:  push O(1); pop O(n); top O(n); empty O(1)
                      — each element moves to q_aux at most once per
                      pop/top call.
    Space complexity: O(n) — the element lives in one of the two
                      queues at any moment.
    """

    def __init__(self):
        self._main = Queue()
        self._aux = Queue()

    def push(self, x):
        self._main.enqueue(x)

    def _drain_to_top(self):
        """Move everything except the top into _aux; return the top.

        After this, _main holds exactly one element (the stack top)
        and _aux holds the rest in original front-to-back order.
        """
        while self._main.size() > 1:
            self._aux.enqueue(self._main.dequeue())
        return self._main.dequeue()

    def pop(self):
        top = self._drain_to_top()
        self._main, self._aux = self._aux, self._main
        return top

    def top(self):
        top = self._drain_to_top()
        self._aux.enqueue(top)  # put it back: it was the back anyway
        self._main, self._aux = self._aux, self._main
        return top

    def empty(self):
        return self._main.is_empty()


class PopExpensiveOneQueueSolution:
    """Same cost profile as the two-queue design, minus the scratch.

    A spare queue is not actually needed for the 'cheap push'
    design: the drained elements are returned to the front of the
    same queue in FIFO order, which reproduces the original order
    exactly (they leave front-first and re-enter back-first in the
    same sequence). The drain loop runs twice for top() — once to
    expose the last element, once to restore — but still O(n).

    Why include it: it proves the spare queue in
    PopExpensiveTwoQueuesSolution is a convenience, not a
    requirement, and it keeps push at true O(1) with a single queue.

    Time complexity:  push O(1); pop O(n); top O(n); empty O(1).
    Space complexity: O(n) — one queue.
    """

    def __init__(self):
        self._q = Queue()

    def push(self, x):
        self._q.enqueue(x)

    def pop(self):
        for _ in range(self._q.size() - 1):
            self._q.enqueue(self._q.dequeue())
        return self._q.dequeue()

    def top(self):
        for _ in range(self._q.size() - 1):
            self._q.enqueue(self._q.dequeue())
        top = self._q.dequeue()
        self._q.enqueue(top)
        return top

    def empty(self):
        return self._q.is_empty()


# --- Tests ---


class ListStackOracle:
    """A plain list-based stack — the semantic reference."""

    def __init__(self):
        self._items = []

    def push(self, x):
        self._items.append(x)

    def pop(self):
        return self._items.pop()

    def top(self):
        return self._items[-1]

    def empty(self):
        return not self._items


SOLUTION_FACTORIES = [
    PushExpensiveSolution,
    PopExpensiveTwoQueuesSolution,
    PopExpensiveOneQueueSolution,
]


class TestImplementStackUsingQueues(unittest.TestCase):
    def _make_all(self):
        return [factory() for factory in SOLUTION_FACTORIES]

    def _drive(self, script, expected_outputs, solutions=None):
        """Run a LeetCode-style call script against every solution.

        script: list of ('push'|'pop'|'top'|'empty', arg_or_None).
        expected_outputs: parallel list of expected return values
        (None for push, which returns nothing).
        """
        for sol in solutions or self._make_all():
            oracle = ListStackOracle()
            with self.subTest(sol=type(sol).__name__, script=script):
                for (op, arg), expected in zip(script, expected_outputs):
                    if op == "push":
                        sol.push(arg)
                        oracle.push(arg)
                    elif op == "pop":
                        got = sol.pop()
                        want = oracle.pop()
                        self.assertEqual(got, want)
                        self.assertEqual(got, expected)
                    elif op == "top":
                        got = sol.top()
                        want = oracle.top()
                        self.assertEqual(got, want)
                        self.assertEqual(got, expected)
                    else:  # empty
                        self.assertEqual(sol.empty(), oracle.empty())
                        self.assertEqual(sol.empty(), expected)

    def test_example_1(self):
        script = [
            ("push", 1), ("push", 2), ("top", None), ("pop", None), ("empty", None),
        ]
        expected = [None, None, 2, 2, False]
        self._drive(script, expected)

    def test_empty_is_true_initially(self):
        script = [("empty", None)]
        self._drive(script, [True])

    def test_single_element_cycle(self):
        script = [
            ("push", 5), ("top", None), ("pop", None),
            ("empty", None), ("push", 7), ("empty", None),
        ]
        expected = [None, 5, 5, True, None, False]
        self._drive(script, expected)

    def test_lifo_order_across_interleaved_operations(self):
        # Interleave pushes and pops: each pop must return the most
        # recent value still on the stack, in strict LIFO order.
        script = [
            ("push", 1), ("push", 2), ("push", 3), ("pop", None),
            ("push", 4), ("top", None), ("pop", None),
            ("pop", None), ("pop", None), ("empty", None),
        ]
        # pop -> 3, top -> 4, pop -> 4, pop -> 2, pop -> 1
        expected = [None, None, None, 3, None, 4, 4, 2, 1, True]
        self._drive(script, expected)

    def test_same_value_pushed_repeatedly(self):
        # Duplicate values must not confuse the drain/rotation
        # bookkeeping: 1 <= x <= 9 means values repeat a lot.
        script = [
            ("push", 3), ("push", 3), ("push", 3),
            ("top", None), ("pop", None), ("pop", None),
            ("top", None), ("pop", None), ("empty", None),
        ]
        expected = [None, None, None, 3, 3, 3, 3, 3, True]
        self._drive(script, expected)

    def test_extreme_values(self):
        script = [
            ("push", 1), ("push", 9), ("top", None),
            ("pop", None), ("top", None), ("pop", None), ("empty", None),
        ]
        expected = [None, None, 9, 9, 1, 1, True]
        self._drive(script, expected)

    def test_at_most_100_calls_full_sequence(self):
        # Constraint: at most 100 calls total. Four rounds of
        # (9 pushes + 1 top + 9 pops + 1 empty) = 80 calls, staying
        # under the ceiling while exercising repeated fill/drain.
        script = []
        expected = []
        for _round in range(4):  # 4 x 20 = 80 calls total
            for x in range(1, 10):
                script.append(("push", x))
                expected.append(None)
            script.append(("top", None))
            expected.append(9)
            for x in reversed(range(1, 10)):
                script.append(("pop", None))
                expected.append(x)
            script.append(("empty", None))
            expected.append(True)
        self.assertEqual(len(script), 80)
        self._drive(script, expected)

    def test_randomized_agreement_with_oracle(self):
        # Cross-check every solution against a plain list stack on a
        # deterministic pseudo-random call sequence (seeded for
        # reproducibility). Per the constraints, pop/top are only
        # emitted when the stack is non-empty; empty is always legal.
        import random

        rng = random.Random(225)
        for _trial in range(50):
            script, expected = [], []
            depth, oracle = 0, ListStackOracle()
            for _step in range(30):
                op = rng.choice(["push", "push", "pop", "top", "empty"])
                if op == "push":
                    x = rng.randint(1, 9)
                    script.append((op, x))
                    expected.append(None)
                    depth += 1
                    oracle.push(x)
                elif op == "pop" and depth > 0:
                    script.append((op, None))
                    expected.append(oracle.pop())
                    depth -= 1
                elif op == "top" and depth > 0:
                    script.append((op, None))
                    expected.append(oracle.top())
                elif op == "empty":
                    script.append((op, None))
                    expected.append(depth == 0)
            self.assertTrue(script, "generated call script must not be empty")
            for sol in self._make_all():
                sim_oracle = ListStackOracle()
                with self.subTest(sol=type(sol).__name__, trial=id(script)):
                    for (op, arg), want in zip(script, expected):
                        if op == "push":
                            sol.push(arg)
                            sim_oracle.push(arg)
                        elif op == "pop":
                            self.assertEqual(sol.pop(), sim_oracle.pop())
                        elif op == "top":
                            self.assertEqual(sol.top(), sim_oracle.top())
                            self.assertEqual(sol.top(), want)
                        else:
                            self.assertEqual(sol.empty(), want)


if __name__ == "__main__":
    unittest.main()
