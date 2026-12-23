import pytest

from algorithms import PriorityQueue
from node import Node


def popAll(queue):
    out = []
    while not queue.isEmpty():
        out.append(queue.pop())
    return out


def test_items_come_out_lowest_priority_first():
    queue = PriorityQueue()
    for name, priority in [("e", 9), ("b", 2), ("d", 7), ("a", 1), ("c", 4)]:
        queue.push(name, priority)
    assert popAll(queue) == ["a", "b", "c", "d", "e"]


def test_pop_returns_the_node_itself_not_the_tuple():
    queue = PriorityQueue()
    node = Node(3, 4)
    queue.push(node, 5)
    assert queue.pop() is node


def test_same_priority_comes_out_in_the_order_it_went_in():
    queue = PriorityQueue()
    for name in ["first", "second", "third", "fourth"]:
        queue.push(name, 3)
    assert popAll(queue) == ["first", "second", "third", "fourth"]


def test_ties_keep_their_order_when_mixed_with_other_priorities():
    queue = PriorityQueue()
    # Names go backwards alphabetically, so without the counter the ties
    # would come out in alphabetical order instead of the order pushed.
    queue.push("z5", 5)
    queue.push("y1", 1)
    queue.push("x5", 5)
    queue.push("w1", 1)
    queue.push("v5", 5)
    queue.push("u0", 0)
    assert popAll(queue) == ["u0", "y1", "w1", "z5", "x5", "v5"]


def test_nodes_with_the_same_priority_never_get_compared():
    # Node has no "<", so a heap of (priority, node) would crash with a
    # TypeError on a tie. The counter stops that from ever happening.
    queue = PriorityQueue()
    nodes = [Node(x, 0) for x in range(50)]
    for node in nodes:
        queue.push(node, 1)
    assert popAll(queue) == nodes


def test_is_empty_before_and_after_popping():
    queue = PriorityQueue()
    assert queue.isEmpty()
    queue.push("a", 2)
    queue.push("b", 1)
    assert not queue.isEmpty()
    queue.pop()
    assert not queue.isEmpty()
    queue.pop()
    assert queue.isEmpty()


def test_same_node_can_be_pushed_twice_with_different_priorities():
    # Dijkstra's pushes a node again when it finds a shorter route, so the
    # queue has to allow it. The cheaper copy comes out first.
    queue = PriorityQueue()
    node = Node(1, 1)
    queue.push(node, 8)
    queue.push(node, 3)
    queue.push("other", 5)
    assert queue.pop() is node
    assert queue.pop() == "other"
    assert queue.pop() is node
    assert queue.isEmpty()


def test_works_with_pushes_between_pops():
    queue = PriorityQueue()
    queue.push("c", 3)
    queue.push("a", 1)
    assert queue.pop() == "a"
    queue.push("b", 2)
    queue.push("d", 4)
    assert popAll(queue) == ["b", "c", "d"]


def test_large_random_set_comes_out_sorted_and_stable():
    import random
    rng = random.Random(1)
    items = [(rng.randint(0, 20), i) for i in range(1000)]
    queue = PriorityQueue()
    # Push -i, so the values go down as they go in: without the counter,
    # ties would come out in the reverse of the order pushed.
    for priority, i in items:
        queue.push(-i, priority)
    expected = [-i for priority, i in sorted(items)]  # sorted keeps ties in order
    assert popAll(queue) == expected


def test_float_priorities_work():
    queue = PriorityQueue()
    queue.push("b", 2.5)
    queue.push("a", 2.25)
    queue.push("c", 10.0)
    assert popAll(queue) == ["a", "b", "c"]


def test_popping_an_empty_queue_raises_an_error():
    queue = PriorityQueue()
    with pytest.raises(IndexError):
        queue.pop()
