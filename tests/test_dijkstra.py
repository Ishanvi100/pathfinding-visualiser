import random
import time

import pytest

from algorithms import BFS, MAX_SNAPSHOT, Algorithm, Dijkstra, PriorityQueue
from grid import Grid
from node import WEIGHTED_COST


def makeGrid(width, height, start, end, walls=(), weights=()):
    grid = Grid(width, height)
    for x, y in walls:
        grid.setObstacle(x, y)
    for x, y in weights:
        grid.setWeight(x, y)
    grid.setStart(*start)
    grid.setEnd(*end)
    return grid


def positions(nodes):
    return [(node.x, node.y) for node in nodes]


def pathCost(path):
    # Cost of entering every cell after the start.
    return sum(node.weight for node in path[1:])


def cheapestCost(grid):
    """Bellman-Ford: keep lowering costs until nothing changes.
    Slow, but simple and written separately from Dijkstra's, so it's a fair check."""
    cost = {node: float("inf") for column in grid.nodes for node in column}
    cost[grid.startNode] = 0
    changed = True
    while changed:
        changed = False
        for column in grid.nodes:
            for node in column:
                if node.cellType == "wall" or cost[node] == float("inf"):
                    continue
                for neighbour in grid.getNeighbours(node):
                    if cost[node] + neighbour.weight < cost[neighbour]:
                        cost[neighbour] = cost[node] + neighbour.weight
                        changed = True
    return cost[grid.endNode]


def checkValidPath(grid, path):
    assert path[0] is grid.startNode
    assert path[-1] is grid.endNode
    for node in path:
        assert node.cellType != "wall"
    for a, b in zip(path, path[1:]):
        assert abs(a.x - b.x) + abs(a.y - b.y) == 1


# --- Basics ---

def test_dijkstra_is_an_algorithm_called_dijkstra():
    assert issubclass(Dijkstra, Algorithm)
    assert Dijkstra.name == "Dijkstra's"


@pytest.mark.parametrize("missing", ["start", "end"])
def test_running_without_a_start_or_end_is_rejected(missing):
    grid = Grid(5, 5)
    if missing == "start":
        grid.setEnd(4, 4)
    else:
        grid.setStart(0, 0)
    with pytest.raises(ValueError):
        Dijkstra().run(grid)


def test_open_grid_gives_a_shortest_path():
    grid = makeGrid(10, 10, (0, 0), (9, 9))
    steps, path = Dijkstra().run(grid)
    assert len(path) == 19
    assert pathCost(path) == 18
    checkValidPath(grid, path)


def test_start_next_to_end():
    grid = makeGrid(5, 5, (2, 2), (3, 2))
    steps, path = Dijkstra().run(grid)
    assert positions(path) == [(2, 2), (3, 2)]
    # (2, 1) above the start is found first and also costs 1, so it is
    # expanded before the end: start, (2, 1), end.
    assert positions(step.currentNode for step in steps) == [(2, 2), (2, 1), (3, 2)]


def test_starting_cost_is_infinity_and_start_is_zero():
    grid = makeGrid(6, 6, (0, 0), (5, 5), walls=[(3, 3)])
    algorithm = Dijkstra()
    algorithm.run(grid)
    assert algorithm.costArray[grid.startNode] == 0
    assert algorithm.costArray[grid.nodes[3][3]] == float("inf")  # wall, never reached
    assert len(algorithm.costArray) == 36


def test_parent_of_the_start_is_none():
    grid = makeGrid(5, 5, (0, 0), (4, 4))
    algorithm = Dijkstra()
    algorithm.run(grid)
    assert algorithm.parent[grid.startNode] is None


# --- Weights ---

def test_goes_around_weights_when_that_is_cheaper():
    # Straight across row 2 costs 5 + 5 + 5 + 1 = 16. Going round row 1 costs 6.
    grid = makeGrid(5, 5, (0, 2), (4, 2), weights=[(1, 2), (2, 2), (3, 2)])
    steps, path = Dijkstra().run(grid)
    assert pathCost(path) == 6
    assert all(node.cellType != "weighted" for node in path)
    checkValidPath(grid, path)


def test_goes_through_a_weight_when_going_round_costs_more():
    # A wall down column 2 with a single weighted gap at (2, 2).
    # Through the gap: 1 + 5 + 1 + 1 = 8. There's no other way.
    walls = [(2, y) for y in range(5) if y != 2]
    grid = makeGrid(5, 5, (0, 2), (4, 2), walls=walls, weights=[(2, 2)])
    steps, path = Dijkstra().run(grid)
    assert (2, 2) in positions(path)
    assert pathCost(path) == 8


def test_weight_on_the_end_cell_is_counted_once():
    grid = makeGrid(5, 5, (0, 0), (2, 0))
    grid.endNode.setCellType("weighted")
    steps, path = Dijkstra().run(grid)
    assert pathCost(path) == 1 + WEIGHTED_COST


def test_dijkstra_beats_bfs_when_there_are_weights():
    grid = makeGrid(7, 5, (0, 2), (6, 2), weights=[(x, 2) for x in range(1, 6)])
    _, bfsPath = BFS().run(grid)
    _, dijkstraPath = Dijkstra().run(grid)
    assert len(bfsPath) < len(dijkstraPath)  # BFS takes fewer cells...
    assert pathCost(dijkstraPath) < pathCost(bfsPath)  # ...but Dijkstra's is cheaper
    assert pathCost(dijkstraPath) == 8
    assert pathCost(bfsPath) == 26


@pytest.mark.parametrize("seed", range(40))
def test_path_is_the_cheapest_possible_on_random_grids(seed):
    rng = random.Random(seed)
    width, height = 12, 10
    cells = [(x, y) for x in range(width) for y in range(height)]
    start, end = rng.sample(cells, 2)
    others = [c for c in cells if c not in (start, end)]
    rng.shuffle(others)
    walls = others[: len(others) // 4]
    weights = others[len(others) // 4: len(others) // 2]
    grid = makeGrid(width, height, start, end, walls=walls, weights=weights)

    steps, path = Dijkstra().run(grid)
    best = cheapestCost(grid)
    if best == float("inf"):
        assert path == []
    else:
        checkValidPath(grid, path)
        assert pathCost(path) == best


# --- Expanded set and out-of-date entries ---

def weightedGrid():
    return makeGrid(8, 8, (0, 0), (7, 7), walls=[(4, y) for y in range(6)],
                    weights=[(1, 0), (2, 2), (2, 3), (6, 6), (5, 7)])


class DoublePushQueue(PriorityQueue):
    """Pushes every entry twice, so every node has an out-of-date copy."""

    def push(self, node, priority):
        super().push(node, priority)
        super().push(node, priority)


def test_cell_weights_never_create_out_of_date_entries():
    # Entering a cell always costs that cell's own weight, and nodes are
    # expanded cheapest first, so the first cost found for a node is already
    # the cheapest. No node is ever pushed twice on this grid.
    grid = weightedGrid()
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    pushes = 1 + sum(len(step.newFrontier) for step in steps)
    assert pushes == len(algorithm.expanded) + steps[-1].queueSize


def test_out_of_date_entries_are_skipped(monkeypatch):
    # Force an out-of-date copy of every entry. Without the skip, every node
    # would be expanded twice and appear twice in the replay.
    grid = weightedGrid()
    normalSteps, normalPath = Dijkstra().run(grid)

    monkeypatch.setattr("algorithms.PriorityQueue", DoublePushQueue)
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)

    expandedNodes = [step.currentNode for step in steps]
    assert len(expandedNodes) == len(set(expandedNodes))
    assert expandedNodes == [step.currentNode for step in normalSteps]
    assert positions(path) == positions(normalPath)


def test_each_node_is_expanded_only_once():
    grid = weightedGrid()
    steps, path = Dijkstra().run(grid)
    expandedNodes = [step.currentNode for step in steps]
    assert len(expandedNodes) == len(set(expandedNodes))


@pytest.mark.parametrize("seed", range(20))
def test_each_node_is_expanded_only_once_on_random_weighted_grids(seed):
    rng = random.Random(100 + seed)
    cells = [(x, y) for x in range(15) for y in range(15)]
    start, end = rng.sample(cells, 2)
    others = [c for c in cells if c not in (start, end)]
    grid = makeGrid(15, 15, start, end, weights=rng.sample(others, 80))
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    expandedNodes = [step.currentNode for step in steps]
    assert len(expandedNodes) == len(set(expandedNodes)) == len(algorithm.expanded)


def test_no_step_is_recorded_for_a_skipped_entry(monkeypatch):
    monkeypatch.setattr("algorithms.PriorityQueue", DoublePushQueue)
    grid = weightedGrid()
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    assert len(steps) == len(algorithm.expanded)


def test_nodes_are_expanded_in_order_of_cost():
    grid = makeGrid(10, 10, (0, 0), (9, 9), weights=[(3, y) for y in range(8)])
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    costs = [algorithm.costArray[step.currentNode] for step in steps]
    assert costs == sorted(costs)


def test_equal_costs_are_expanded_in_the_order_they_were_found():
    # From (2, 2) the neighbours are found up, right, down, left, all at cost 1.
    grid = makeGrid(5, 5, (2, 2), (4, 4))
    steps, path = Dijkstra().run(grid)
    assert positions(step.currentNode for step in steps[1:5]) == [(2, 1), (3, 2), (2, 3), (1, 2)]


def test_new_frontier_never_holds_an_expanded_node_or_a_wall():
    grid = makeGrid(8, 8, (0, 0), (7, 7), walls=[(4, y) for y in range(6)], weights=[(2, 2), (2, 3)])
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    expandedSoFar = set()
    for step in steps:
        expandedSoFar.add(step.currentNode)
        for node in step.newFrontier:
            assert node not in expandedSoFar
            assert node.cellType != "wall"


# --- Steps ---

def test_first_step_expands_the_start():
    grid = makeGrid(5, 5, (2, 2), (4, 4))
    steps, path = Dijkstra().run(grid)
    assert steps[0].currentNode is grid.startNode
    assert positions(steps[0].newFrontier) == [(2, 1), (3, 2), (2, 3), (1, 2)]


def test_last_step_expands_the_end_with_an_empty_frontier():
    grid = makeGrid(6, 6, (0, 0), (5, 5))
    steps, path = Dijkstra().run(grid)
    assert steps[-1].currentNode is grid.endNode
    assert steps[-1].newFrontier == []


def test_steps_are_numbered_from_one():
    grid = makeGrid(6, 6, (0, 0), (5, 5))
    steps, path = Dijkstra().run(grid)
    assert [step.stepNumber for step in steps] == list(range(1, len(steps) + 1))


def test_snapshot_entries_are_node_g_zero_g_in_pop_order():
    grid = makeGrid(8, 8, (0, 0), (7, 7), weights=[(1, 1), (2, 0), (0, 3)])
    steps, path = Dijkstra().run(grid)
    for step in steps:
        gs = [g for node, g, h, f in step.queueSnapshot]
        assert gs == sorted(gs)
        for node, g, h, f in step.queueSnapshot:
            assert h == 0
            assert f == g


def test_snapshot_is_capped_at_twenty_but_queue_size_is_not():
    grid = makeGrid(40, 40, (20, 20), (0, 0))
    steps, path = Dijkstra().run(grid)
    assert max(step.queueSize for step in steps) > MAX_SNAPSHOT
    for step in steps:
        assert len(step.queueSnapshot) == min(MAX_SNAPSHOT, step.queueSize)


def test_snapshot_shows_what_actually_comes_out_next():
    # The snapshot at step n should list, in order, the entries popped next.
    grid = makeGrid(6, 6, (0, 0), (5, 5))
    steps, path = Dijkstra().run(grid)
    for this, following in zip(steps, steps[1:]):
        if this.queueSnapshot:
            # No out-of-date entries on an open grid, so the next pop is the next step.
            assert this.queueSnapshot[0][0] is following.currentNode


# --- No path ---

def test_walled_in_start_gives_an_empty_path_and_one_step():
    grid = makeGrid(9, 9, (4, 4), (8, 8), walls=[(4, 3), (5, 4), (4, 5), (3, 4)])
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    assert path == []
    assert algorithm.finalPath == []
    assert len(steps) == 1
    assert steps[0].newFrontier == []
    assert steps[0].queueSize == 0


def test_no_path_expands_every_reachable_cell_once():
    walls = [(5, y) for y in range(10)]
    grid = makeGrid(10, 10, (0, 0), (9, 9), walls=walls, weights=[(2, 2)])
    steps, path = Dijkstra().run(grid)
    assert path == []
    expandedNodes = [step.currentNode for step in steps]
    assert len(expandedNodes) == len(set(expandedNodes)) == 50


# --- Reruns, grid unchanged, speed ---

def test_running_twice_starts_fresh():
    grid = makeGrid(8, 8, (0, 0), (7, 7), weights=[(3, 3)])
    algorithm = Dijkstra()
    first = algorithm.run(grid)
    second = algorithm.run(grid)
    assert len(first[0]) == len(second[0])
    assert positions(first[1]) == positions(second[1])


def test_running_does_not_change_the_grid():
    grid = makeGrid(8, 8, (0, 0), (7, 7), walls=[(4, 4)], weights=[(2, 2)])
    before = [(n.x, n.y, n.cellType, n.weight) for column in grid.nodes for n in column]
    Dijkstra().run(grid)
    after = [(n.x, n.y, n.cellType, n.weight) for column in grid.nodes for n in column]
    assert before == after


def test_largest_grid_finishes_quickly():
    rng = random.Random(7)
    cells = [(x, y) for x in range(100) for y in range(100) if (x, y) not in ((0, 0), (99, 99))]
    grid = makeGrid(100, 100, (0, 0), (99, 99), weights=rng.sample(cells, 3000))
    begin = time.perf_counter()
    steps, path = Dijkstra().run(grid)
    assert time.perf_counter() - begin < 2
    assert path


# --- PriorityQueue helpers used by Dijkstra's ---

def test_priority_queue_size_counts_every_entry():
    queue = PriorityQueue()
    assert queue.size() == 0
    queue.push("a", 3)
    queue.push("a", 1)
    assert queue.size() == 2
    queue.pop()
    assert queue.size() == 1


# --- Queue snapshot: out-of-date entries removed, sorted, first 20 ---

class StalePushQueue(PriorityQueue):
    """Also pushes a dearer copy of every entry, which is out of date at once.
    Keeps every queue it makes, so the tests can look at the raw heap."""
    made = []
    extra = 10

    def __init__(self):
        super().__init__()
        StalePushQueue.made.append(self)

    def push(self, node, priority):
        super().push(node, priority)
        super().push(node, priority + self.extra)


def snapshotView(steps):
    return [([(positions([node])[0], g, h, f) for node, g, h, f in step.queueSnapshot], step.queueSize)
            for step in steps]


def makeEntryTester(expanded=(), costs=None):
    # A Dijkstra object with its expanded set and costs filled in by hand.
    algorithm = Dijkstra()
    algorithm.expanded = set(expanded)
    algorithm.costArray = costs or {}
    return algorithm


def test_valid_entries_removes_expanded_nodes():
    queue = PriorityQueue()
    queue.push("a", 1)
    queue.push("b", 2)
    algorithm = makeEntryTester(expanded={"a"}, costs={"a": 1, "b": 2})
    assert [node for g, counter, node in algorithm.validEntries(queue)] == ["b"]


def test_valid_entries_removes_entries_dearer_than_the_current_cost():
    queue = PriorityQueue()
    queue.push("a", 7)   # found first at 7 ...
    queue.push("a", 3)   # ... then more cheaply at 3
    queue.push("b", 5)
    algorithm = makeEntryTester(costs={"a": 3, "b": 5})
    assert [(node, g) for g, counter, node in algorithm.validEntries(queue)] == [("a", 3), ("b", 5)]


def test_valid_entries_keeps_an_entry_equal_to_the_current_cost():
    queue = PriorityQueue()
    queue.push("a", 4)
    algorithm = makeEntryTester(costs={"a": 4})
    assert len(algorithm.validEntries(queue)) == 1


def test_valid_entries_are_sorted_with_ties_in_push_order():
    queue = PriorityQueue()
    pushes = [("z", 5), ("y", 1), ("x", 5), ("w", 1), ("v", 5), ("u", 0)]
    for name, priority in pushes:
        queue.push(name, priority)
    algorithm = makeEntryTester(costs=dict(pushes))
    assert [node for g, counter, node in algorithm.validEntries(queue)] == ["u", "y", "w", "z", "x", "v"]
    # validEntries only reads the heap: nothing is removed from the queue.
    assert queue.size() == 6
    assert [queue.pop() for _ in range(6)] == ["u", "y", "w", "z", "x", "v"]


def test_out_of_date_entries_are_left_out_of_the_snapshot_and_queue_size(monkeypatch):
    # The dearer copies change nothing the user sees: every snapshot and
    # queueSize match a normal run exactly.
    grid = weightedGrid()
    normalSteps, normalPath = Dijkstra().run(grid)
    monkeypatch.setattr("algorithms.PriorityQueue", StalePushQueue)
    staleSteps, stalePath = Dijkstra().run(grid)
    assert snapshotView(staleSteps) == snapshotView(normalSteps)


def test_queue_size_is_the_valid_entries_not_the_raw_heap_length(monkeypatch):
    grid = weightedGrid()
    StalePushQueue.made = []
    monkeypatch.setattr("algorithms.PriorityQueue", StalePushQueue)
    steps, path = Dijkstra().run(grid)
    queue = StalePushQueue.made[-1]
    # The heap still holds the dearer copies, but queueSize leaves them out.
    assert queue.size() > steps[-1].queueSize
    # Each valid entry still has its dearer copy waiting behind it.
    assert queue.size() >= 2 * steps[-1].queueSize


def test_snapshot_never_shows_an_expanded_node(monkeypatch):
    # Every node pushed twice: after a node is expanded, its other copy stays
    # in the heap and must not be shown.
    monkeypatch.setattr("algorithms.PriorityQueue", DoublePushQueue)
    grid = weightedGrid()
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    expandedSoFar = set()
    for step in steps:
        expandedSoFar.add(step.currentNode)
        for node, g, h, f in step.queueSnapshot:
            assert node not in expandedSoFar


def test_snapshot_holds_the_twenty_cheapest_valid_entries(monkeypatch):
    # A big open grid with weights, so the queue is well over 20 entries.
    rng = random.Random(7)
    cells = [(x, y) for x in range(30) for y in range(30) if (x, y) not in ((15, 15), (0, 0))]
    grid = makeGrid(30, 30, (15, 15), (0, 0), weights=rng.sample(cells, 250))
    StalePushQueue.made = []
    monkeypatch.setattr("algorithms.PriorityQueue", StalePushQueue)
    algorithm = Dijkstra()
    steps, path = algorithm.run(grid)
    assert max(step.queueSize for step in steps) > MAX_SNAPSHOT
    for step in steps:
        gs = [g for node, g, h, f in step.queueSnapshot]
        assert gs == sorted(gs)
        assert len(step.queueSnapshot) == min(MAX_SNAPSHOT, step.queueSize)
        # The dearer copies are never shown, so no node appears twice.
        nodes = [node for node, g, h, f in step.queueSnapshot]
        assert len(nodes) == len(set(nodes))


# --- Paper grid: the hand trace from the design ---
#
#        0  1  2  3  4        Positions in the hand trace are (row, column),
#   0    1  1  1  1  #        so (1, 0) is x = 0, y = 1 in the code.
#   1    S  5  5  E  1
#   2    1  5  5  1  1
#   3    1  #  1  1  1
#   4    1  1  1  1  1

def paperGrid():
    return makeGrid(5, 5, (0, 1), (3, 1), walls=[(4, 0), (1, 3)],
                    weights=[(1, 1), (2, 1), (1, 2), (2, 2)])


def rowCol(nodes):
    return [(node.y, node.x) for node in nodes]


# Step, expanded:g, pushed:g, queue afterwards (front to back), all as (row, column).
HAND_TRACE = [
    (1, ((1, 0), 0), [((0, 0), 1), ((1, 1), 5), ((2, 0), 1)], [((0, 0), 1), ((2, 0), 1), ((1, 1), 5)]),
    (2, ((0, 0), 1), [((0, 1), 2)], [((2, 0), 1), ((0, 1), 2), ((1, 1), 5)]),
    (3, ((2, 0), 1), [((2, 1), 6), ((3, 0), 2)], [((0, 1), 2), ((3, 0), 2), ((1, 1), 5), ((2, 1), 6)]),
    (4, ((0, 1), 2), [((0, 2), 3)], [((3, 0), 2), ((0, 2), 3), ((1, 1), 5), ((2, 1), 6)]),
    (5, ((3, 0), 2), [((4, 0), 3)], [((0, 2), 3), ((4, 0), 3), ((1, 1), 5), ((2, 1), 6)]),
    (6, ((0, 2), 3), [((0, 3), 4), ((1, 2), 8)],
     [((4, 0), 3), ((0, 3), 4), ((1, 1), 5), ((2, 1), 6), ((1, 2), 8)]),
    (7, ((4, 0), 3), [((4, 1), 4)], [((0, 3), 4), ((4, 1), 4), ((1, 1), 5), ((2, 1), 6), ((1, 2), 8)]),
    (8, ((0, 3), 4), [((1, 3), 5)], [((4, 1), 4), ((1, 1), 5), ((1, 3), 5), ((2, 1), 6), ((1, 2), 8)]),
    (9, ((4, 1), 4), [((4, 2), 5)], [((1, 1), 5), ((1, 3), 5), ((4, 2), 5), ((2, 1), 6), ((1, 2), 8)]),
    (10, ((1, 1), 5), [], [((1, 3), 5), ((4, 2), 5), ((2, 1), 6), ((1, 2), 8)]),
    (11, ((1, 3), 5), [], [((4, 2), 5), ((2, 1), 6), ((1, 2), 8)]),
]
HAND_PATH = [(1, 0), (0, 0), (0, 1), (0, 2), (0, 3), (1, 3)]


def traceOf(algorithm, steps):
    return [(step.stepNumber,
             (rowCol([step.currentNode])[0], algorithm.costArray[step.currentNode]),
             [(rowCol([node])[0], algorithm.costArray[node]) for node in step.newFrontier],
             [(rowCol([node])[0], g) for node, g, h, f in step.queueSnapshot])
            for step in steps]


def test_paper_grid_gives_the_same_steps_and_queues_as_the_hand_trace():
    algorithm = Dijkstra()
    steps, path = algorithm.run(paperGrid())
    assert traceOf(algorithm, steps) == HAND_TRACE
    assert [step.queueSize for step in steps] == [len(queue) for *rest, queue in HAND_TRACE]


def test_paper_grid_gives_the_same_path_as_the_hand_trace():
    steps, path = Dijkstra().run(paperGrid())
    assert rowCol(path) == HAND_PATH
    assert pathCost(path) == 5


def test_paper_grid_tie_is_broken_by_the_order_pushed():
    # After step 8, (1, 1) and the end (1, 3) both have g = 5. (1, 1) was
    # pushed first, in step 1, so it is expanded first.
    steps, path = Dijkstra().run(paperGrid())
    assert rowCol([steps[9].currentNode, steps[10].currentNode]) == [(1, 1), (1, 3)]


def test_t5_path_goes_around_the_weighted_cells():
    grid = paperGrid()
    steps, path = Dijkstra().run(grid)
    assert all(node.cellType != "weighted" for node in path)
    assert len(path) - 1 == 5
    assert pathCost(path) == 5


def test_t6_bfs_has_fewer_moves_but_a_higher_cost():
    grid = paperGrid()
    bfsSteps, bfsPath = BFS().run(grid)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    assert rowCol(bfsPath) == [(1, 0), (1, 1), (1, 2), (1, 3)]
    assert len(bfsPath) - 1 == 3 < len(dijkstraPath) - 1 == 5
    assert pathCost(bfsPath) == 11 > pathCost(dijkstraPath) == 5


def test_paper_grid_has_no_node_expanded_twice():
    steps, path = Dijkstra().run(paperGrid())
    expandedNodes = [step.currentNode for step in steps]
    assert len(expandedNodes) == len(set(expandedNodes))


class SlightlyStalePushQueue(StalePushQueue):
    """The dearer copy costs only 1 more, so most come out before the end is
    reached and have to be skipped."""
    extra = 1


def test_paper_grid_with_out_of_date_entries_still_matches_the_hand_trace(monkeypatch):
    # A copy of every entry, 1 dearer, is pushed on purpose. None of them
    # should appear in any snapshot or queueSize, and none should be expanded
    # again, so the trace is unchanged.
    monkeypatch.setattr("algorithms.PriorityQueue", SlightlyStalePushQueue)
    algorithm = Dijkstra()
    steps, path = algorithm.run(paperGrid())
    assert traceOf(algorithm, steps) == HAND_TRACE
    assert [step.queueSize for step in steps] == [len(queue) for *rest, queue in HAND_TRACE]
    assert rowCol(path) == HAND_PATH


def test_a_cost_that_improves_leaves_an_out_of_date_entry_that_is_not_shown():
    # A node found first at cost 9 and then more cheaply at cost 4 has two
    # entries in the heap. Only the cheaper one is shown and counted.
    grid = paperGrid()
    node = grid.getNode(4, 4)
    other = grid.getNode(3, 4)
    queue = PriorityQueue()
    queue.push(node, 9)
    queue.push(other, 6)
    queue.push(node, 4)
    algorithm = makeEntryTester(costs={node: 4, other: 6})
    algorithm.recordQueueStep(grid.startNode, [], queue)
    step = algorithm.steps[-1]
    assert [(entry[0], entry[1]) for entry in step.queueSnapshot] == [(node, 4), (other, 6)]
    assert step.queueSize == 2
    assert queue.size() == 3


# --- No weights: Dijkstra's costs the same as BFS ---

@pytest.mark.parametrize("seed", range(30))
def test_without_weights_dijkstra_costs_the_same_as_bfs(seed):
    rng = random.Random(500 + seed)
    cells = [(x, y) for x in range(12) for y in range(12)]
    start, end = rng.sample(cells, 2)
    others = [c for c in cells if c not in (start, end)]
    grid = makeGrid(12, 12, start, end, walls=rng.sample(others, 35))
    bfsSteps, bfsPath = BFS().run(grid)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    assert pathCost(dijkstraPath) == pathCost(bfsPath)
    assert len(dijkstraPath) == len(bfsPath)


def test_without_weights_the_paper_grid_costs_the_same_as_bfs():
    grid = makeGrid(5, 5, (0, 1), (3, 1), walls=[(4, 0), (1, 3)])
    bfsSteps, bfsPath = BFS().run(grid)
    dijkstraSteps, dijkstraPath = Dijkstra().run(grid)
    assert pathCost(dijkstraPath) == pathCost(bfsPath) == 3
