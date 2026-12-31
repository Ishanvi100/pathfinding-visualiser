"""Part 4: the queue snapshot for A*.

Each entry is (node, g, h, f) with all three values filled in. An entry is out
of date if its node has been expanded, or if its priority is higher than that
node's current g + h.
"""
import pytest

from algorithms import MAX_SNAPSHOT, AStar, PriorityQueue, manhattanDistance
from grid import Grid
from test_dijkstra import (SlightlyStalePushQueue, StalePushQueue, makeGrid,
                           positions, snapshotView)
from test_heuristic import randomGrid


def view(step):
    return [((node.x, node.y), g, h, f) for node, g, h, f in step.queueSnapshot]


# --- validEntries, with the queue filled in by hand ---

@pytest.fixture
def grid():
    return Grid(10, 10)


def makeEntryTester(grid, end, expanded=(), costs=None):
    # An AStar object with its end, expanded set and costs filled in by hand.
    astar = AStar()
    astar.end = grid.getNode(*end)
    astar.expanded = {grid.getNode(*p) for p in expanded}
    astar.costArray = {grid.getNode(*p): g for p, g in (costs or {}).items()}
    return astar


def validPositions(astar, queue):
    return [((node.x, node.y), f) for f, counter, node in astar.validEntries(queue)]


def test_an_entry_equal_to_g_plus_h_is_kept(grid):
    # (5, 5) has g = 3 and h = 8, so its entry has priority 11. That is higher
    # than g on its own, so comparing with g (Dijkstra's old rule) would wrongly
    # remove it.
    astar = makeEntryTester(grid, end=(9, 9), costs={(5, 5): 3})
    queue = PriorityQueue()
    queue.push(grid.getNode(5, 5), 11)
    assert validPositions(astar, queue) == [((5, 5), 11)]


def test_an_entry_dearer_than_g_plus_h_is_removed(grid):
    # (5, 5) was found first with g = 7 (f = 15), then more cheaply with g = 3 (f = 11).
    astar = makeEntryTester(grid, end=(9, 9), costs={(5, 5): 3, (8, 9): 2})
    queue = PriorityQueue()
    queue.push(grid.getNode(5, 5), 15)
    queue.push(grid.getNode(8, 9), 3)
    queue.push(grid.getNode(5, 5), 11)
    assert validPositions(astar, queue) == [((8, 9), 3), ((5, 5), 11)]


def test_an_expanded_node_is_removed(grid):
    astar = makeEntryTester(grid, end=(9, 9), expanded=[(5, 5)], costs={(5, 5): 3, (6, 6): 4})
    queue = PriorityQueue()
    queue.push(grid.getNode(5, 5), 11)
    queue.push(grid.getNode(6, 6), 10)
    assert validPositions(astar, queue) == [((6, 6), 10)]


def test_entries_are_in_order_of_f_not_g(grid):
    # (0, 0) has the lowest g but is far from the end, so it comes out last.
    costs = {(0, 0): 1, (8, 8): 5, (7, 9): 4, (9, 7): 4}
    astar = makeEntryTester(grid, end=(9, 9), costs=costs)
    queue = PriorityQueue()
    for p, g in costs.items():
        queue.push(grid.getNode(*p), g + manhattanDistance(grid.getNode(*p), astar.end))
    # f: (0, 0) = 1 + 18 = 19, (8, 8) = 5 + 2 = 7, (7, 9) = 4 + 2 = 6, (9, 7) = 4 + 2 = 6
    assert validPositions(astar, queue) == [((7, 9), 6), ((9, 7), 6), ((8, 8), 7), ((0, 0), 19)]


# --- Entries from real runs ---

@pytest.mark.parametrize("seed", range(30))
def test_every_entry_has_g_h_and_f_filled_in(seed):
    grid = randomGrid(seed)
    steps, path = AStar().run(grid)
    for step in steps:
        for node, g, h, f in step.queueSnapshot:
            for value in (g, h, f):
                assert value is not None
                assert type(value) is int
            assert g >= 1  # the start is never in the queue after step 1
            assert h == manhattanDistance(node, grid.endNode)
            assert f == g + h


def smallGrid():
    # 5 x 5, start (1, 3), end (2, 2), wall (2, 3), weight (1, 2).
    # (1, 1) is first reached through the weight with g = 6, h = 2, f = 8.
    # At step 9 it is reached more cheaply through (0, 1) with g = 4, f = 6,
    # which leaves the f = 8 entry out of date in the heap.
    return makeGrid(5, 5, (1, 3), (2, 2), walls=[(2, 3)], weights=[(1, 2)])


class RecordingQueue(PriorityQueue):
    made = []

    def __init__(self):
        super().__init__()
        RecordingQueue.made.append(self)


def test_small_grid_the_out_of_date_entry_is_not_shown(monkeypatch):
    RecordingQueue.made = []
    monkeypatch.setattr("algorithms.PriorityQueue", RecordingQueue)
    steps, path = AStar().run(smallGrid())
    assert positions(path) == [(1, 3), (1, 2), (2, 2)]
    assert len(steps) == 10

    # Step 6: (1, 1) is found through the weight, g = 6, h = 2, f = 8.
    assert view(steps[5]) == [((0, 4), 2, 4, 6), ((3, 4), 3, 3, 6), ((0, 1), 3, 3, 6),
                              ((2, 2), 6, 0, 6), ((1, 1), 6, 2, 8)]
    assert steps[5].queueSize == 5

    # Step 9: (1, 1) is found again through (0, 1), g = 4, f = 6. It is shown
    # once, with the new values, and moves up the queue.
    assert view(steps[8]) == [((2, 2), 6, 0, 6), ((3, 3), 4, 2, 6), ((1, 1), 4, 2, 6),
                              ((4, 4), 4, 4, 8), ((0, 0), 4, 4, 8)]
    assert steps[8].queueSize == 5

    # At the end the heap still holds the old f = 8 copy of (1, 1).
    heap = RecordingQueue.made[-1].heap
    assert (8, (1, 1)) in [(f, (node.x, node.y)) for f, counter, node in heap]


def recordHeaps(monkeypatch):
    """Copy the raw heap and the expanded set each time a step is recorded."""
    seen = []
    real = AStar.recordQueueStep

    def recording(self, current, newFrontier, priorityQueue):
        seen.append((list(priorityQueue.heap), set(self.expanded)))
        real(self, current, newFrontier, priorityQueue)

    monkeypatch.setattr(AStar, "recordQueueStep", recording)
    return seen


def test_queue_size_counts_each_waiting_node_once_on_random_grids(monkeypatch):
    seen = recordHeaps(monkeypatch)
    stepsWithOutOfDate = 0
    for seed in range(60):
        del seen[:]
        steps, path = AStar().run(randomGrid(seed))
        assert len(seen) == len(steps)
        for step, (heap, expanded) in zip(steps, seen):
            waiting = [node for f, counter, node in heap if node not in expanded]
            # Each node still waiting has exactly one valid entry.
            assert step.queueSize == len(set(waiting))
            shown = [node for node, g, h, f in step.queueSnapshot]
            assert len(shown) == len(set(shown)) == min(MAX_SNAPSHOT, step.queueSize)
            if len(waiting) > len(set(waiting)):
                stepsWithOutOfDate += 1
    # Make sure the test really met out-of-date entries for nodes not yet expanded.
    assert stepsWithOutOfDate > 0


@pytest.mark.parametrize("queueClass", [StalePushQueue, SlightlyStalePushQueue])
@pytest.mark.parametrize("seed", range(10))
def test_extra_dearer_copies_change_nothing(monkeypatch, queueClass, seed):
    grid = randomGrid(seed)
    normalSteps, normalPath = AStar().run(grid)
    monkeypatch.setattr("algorithms.PriorityQueue", queueClass)
    staleSteps, stalePath = AStar().run(grid)
    assert snapshotView(staleSteps) == snapshotView(normalSteps)
    assert positions(stalePath) == positions(normalPath)


def test_snapshot_is_capped_at_twenty_but_queue_size_is_not():
    grid = makeGrid(40, 40, (0, 0), (39, 39), walls=[(x, 20) for x in range(1, 40)])
    steps, path = AStar().run(grid)
    assert max(step.queueSize for step in steps) > MAX_SNAPSHOT
    for step in steps:
        assert len(step.queueSnapshot) == min(MAX_SNAPSHOT, step.queueSize)
